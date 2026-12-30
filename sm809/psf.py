"""Import .psf profiles saved by the vendor's Windows app (read-only).

The app keeps them in %APPDATA%\\GamingMouseData*\\config\\default0.psf ... as
UTF-16 INI text. Fields named ...Value hold the bytes sent to the mouse, so button
codes, DPI and so on decode the same way as in protocol.py.

Macro data (AllAction) is a list of 8-byte records:
    [key, 0x80 if released, 0, 0, type, 0, delay high, delay low]
where key is a Windows virtual-key code, or 0xE0 for the left mouse button.
"""

from __future__ import annotations

import copy
import re
import tomllib
from pathlib import Path

from . import profile
from . import protocol as p

VK = {0x0D: "enter", 0x1B: "esc", 0x08: "backspace", 0x09: "tab", 0x20: "space", 0x14: "capslock",
      0xBD: "-", 0xBB: "=", 0xDB: "[", 0xDD: "]", 0xDC: "\\", 0xBA: ";", 0xDE: "'", 0xC0: "`",
      0xBC: ",", 0xBE: ".", 0xBF: "/", 0x2C: "printscreen", 0x91: "scrolllock", 0x13: "pause",
      0x2D: "insert", 0x24: "home", 0x21: "pageup", 0x2E: "delete", 0x23: "end", 0x22: "pagedown",
      0x27: "arrow-right", 0x25: "arrow-left", 0x28: "arrow-down", 0x26: "arrow-up",
      0x90: "numlock", 0x6F: "kp/", 0x6A: "kp*", 0x6D: "kp-", 0x6B: "kp+", 0x6E: "kp.",
      0x10: "shift", 0xA0: "shift", 0xA1: "shift", 0x11: "ctrl", 0xA2: "ctrl", 0xA3: "ctrl",
      0x12: "alt", 0xA4: "alt", 0xA5: "alt", 0x5B: "win", 0x5C: "win",
      0xE0: "mouse-left"}
VK.update({0x41 + i: chr(ord("a") + i) for i in range(26)})
VK.update({0x30 + i: str(i) for i in range(10)})
VK.update({0x60 + i: f"kp{i}" for i in range(10)})
VK.update({0x70 + i: f"f{i + 1}" for i in range(12)})

MACRO_MODES = {1: "hold", 2: "repeat", 4: "toggle"}
# Key0..Key15 are in the firmware's slot order; the wheel slots aren't stored.
SLOTS = [b for _, order in p.BUTTON_PACKETS for b in order if b not in (17, 18)]


class PsfError(ValueError):
    pass


def _first(table: dict, value):
    return next((k for k, v in table.items() if v == value), None)


def action_name(code: bytes) -> str:
    """The sm809 action for a 3-byte button code (the reverse of p.action_code)."""
    kind, a, b = code
    name = None
    if kind == 0x10 and b == 0:
        name = _first(p.MOUSE_MASK, a)
    elif kind == 0x30:
        name = f"fire:{a}:{b}"
    elif kind == 0x50:
        name = f"dpi-lock:{(a + 1) * 100}"
    elif kind == 0x70:
        mods = [_first(p.MODIFIERS, 1 << i) for i in range(8) if a >> i & 1]
        key = _first(p.KEYS, b) if b else None
        if key or not b:
            name = "+".join(mods + ([key] if key else []))
    elif kind == 0x80:
        usage = a | b << 8
        name = _first(p.CONSUMER, usage) or f"consumer:{usage:#x}"
    else:
        name = _first(p.SIMPLE_ACTIONS, [kind, a, b])
    try:
        if name and bytes(p.action_code(name, 1)) == bytes(code):
            return name
    except p.ProtocolError:
        pass
    return "raw:" + ",".join(f"{x:02x}" for x in code)


def macro_steps(data: bytes) -> list[str]:
    steps, held = [], []
    for i in range(0, len(data) - 7, 8):
        r = data[i:i + 8]
        delay = r[6] << 8 | r[7]
        if r[0] == 0:  # padding, or a plain delay
            if delay:
                steps.append(f"delay:{delay}")
            continue
        key = VK.get(r[0])
        if key is None:
            raise PsfError(f"unknown key code {r[0]:#04x}")
        up = bool(r[1] & 0x80)
        if up and key in held:
            held.remove(key)
        elif not up and key not in held:
            held.append(key)
        steps.append(f"{'up' if up else 'down'}:{key}" + (f"@{delay}" if delay else ""))
    # Recordings can miss the last release; never leave a key stuck.
    return steps + [f"up:{key}" for key in reversed(held)]


def slow_clicks(steps: list[str]) -> list[str]:
    """Stretch mouse clicks that libinput would filter out as switch bounce."""
    out = []
    for step in steps:
        event, _, wait = step.partition("@")
        if ":mouse-" in event and int(wait or 0) < p.DEBOUNCE_SAFE:
            step = f"{event}@{p.DEBOUNCE_SAFE}"
        out.append(step)
    return out


def parse(text: str) -> tuple[str, dict, list[str]]:
    """Return (profile name, profile, warnings)."""
    d = {}
    for line in text.lstrip("\ufeff").splitlines():
        key, eq, val = line.strip().partition("=")
        if eq:
            d.setdefault(key.strip(), val.strip())
    if "Key0Value" not in d:
        raise PsfError("this doesn't look like a profile from the SM809 Windows app")
    prof = copy.deepcopy(tomllib.loads(profile.default_text()))
    prof["macros"] = {}
    warnings = []

    macros = {int(m[1]): (m[2].strip(), int(m[3]), bytes.fromhex(m[4])) for m in re.finditer(
        r"MacroKey(\d+)Name=([^\r\n]*)\s+MacroActionNum=(\d+)\s+AllAction=((?:[0-9A-Fa-f]{2})*)", text)}
    for slot, button in enumerate(SLOTS):
        name = p.BUTTON_NAMES[button]
        try:
            code = bytes.fromhex(d[f"Key{slot}Value"])[:3]
            if len(code) != 3:
                raise ValueError
        except (KeyError, ValueError):
            warnings.append(f"{name}: no action in the file, using the factory default")
            continue
        if code[0] != 0x90:
            action = action_name(code)
            if action.startswith("fire:") and code[1] < p.AUTOCLICK_LINUX_MIN:
                action = f"autoclick:left:{p.AUTOCLICK_LINUX_MIN}:{code[2] or 'hold'}"
                warnings.append(f"{name}: fire key slowed down from {code[1]} to {p.AUTOCLICK_LINUX_MIN} ms; "
                                "Linux ignores faster clicks")
            prof["buttons"][name] = action
            continue
        title, count, data = macros.get(slot, ("", 0, b""))
        mode = MACRO_MODES.get(code[1] >> 4)
        try:
            steps = macro_steps(data[:8 * count])
            if not steps or not mode:
                raise PsfError("empty or unknown macro")
            p.macro_events(steps)
        except (PsfError, p.ProtocolError) as e:
            prof["buttons"][name] = "disable"
            warnings.append(f"{name}: macro {title!r} not imported ({e}); button disabled")
            continue
        slower = slow_clicks(steps)
        if slower != steps:
            steps = slower
            warnings.append(f"{name}: clicks in macro {title!r} slowed down to {p.DEBOUNCE_SAFE} ms "
                            "per press and release; Linux ignores faster ones")
        macro = {"mode": "once" if mode == "repeat" and code[2] <= 1 else mode,
                 "repeat": max(code[2], 1), "steps": steps}
        title = base = title or f"macro-{name}"
        n = 2
        while prof["macros"].get(title, macro) != macro:
            title, n = f"{base}-{n}", n + 1
        prof["macros"][title] = macro
        prof["buttons"][name] = f"macro:{title}"

    def number(key, default, base=16):
        try:
            return int(d[key][:2] if base == 16 else d[key], base)
        except (KeyError, ValueError):
            return default

    mask = number("DPIOffOnFlagValue", 0)
    stages, colors = [], []
    for i in range(p.MAX_STAGES):
        raw = d.get(f"XYSetting{i + 1}ValueX") or d.get(f"XYSetting{i + 1}Value")
        if mask >> i & 1 and raw:
            stages.append((int(raw, 16) + 1) * 100)
            color = d.get(f"DPILevelIndication{i}Valuer", "")[:6]
            colors.append("#" + color.lower() if re.fullmatch("[0-9a-fA-F]{6}", color) else "#ffffff")
    if stages:
        current = min(number("CurrentDPILevelValue", 0), len(stages) - 1) + 1
        prof["dpi"] = {"stages": stages, "current": current, "colors": colors}
    perf, power = prof["performance"], prof["power"]
    perf["polling_rate"] = p.RATE_NAMES.get(number("PollingRateValue", 0), perf["polling_rate"])
    if number("LiftDetectionValue", 0) in (1, 2):
        perf["lift_off_mm"] = number("LiftDetectionValue", 0)
    perf["angle_snap"] = bool(number("AngleSnap", perf["angle_snap"], 10))
    perf["motion_sync"] = bool(number("MotionSync", perf["motion_sync"], 10))
    perf["ripple_control"] = bool(number("RippleControl", perf["ripple_control"], 10))
    power["sleep"] = max(1, min(number("PowerDownTime", power["sleep"], 10), 20))
    power["motion_wake"] = bool(number("MotionWakeup", power["motion_wake"], 10))
    power["motion_lighting"] = bool(number("MoveLightingOnOffMode", power["motion_lighting"], 10))
    prof["lighting"]["mode"] = p.LIGHT_NAMES.get(number("Lighting1ModeValue", -1), prof["lighting"]["mode"])
    profile.compile_sections(prof, lambda: 0, wheel=False)  # must be something the mouse accepts
    return d.get("ProfileName", ""), prof, warnings


def import_file(path: str | Path) -> tuple[str, list[str]]:
    """Save a .psf as a new profile (never overwriting one). Returns (name, warnings)."""
    try:
        text = Path(path).read_bytes().decode("utf-16-le")
    except UnicodeDecodeError as e:
        raise PsfError("this doesn't look like a profile from the SM809 Windows app") from e
    name, prof, warnings = parse(text)
    name = base = re.sub(r"[^\w-]+", "-", name or Path(path).stem).strip("-") or "windows"
    n, taken = 2, profile.list_profiles()
    while name in taken:
        name, n = f"{base}-{n}", n + 1
    profile.save(name, prof)
    return name, warnings
