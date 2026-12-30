import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from sm809 import profile, psf
from sm809 import protocol as p


def rec(key, up=False, delay=0):
    return bytes([key, 0x80 if up else 0, 0, 0, 3, 0, delay >> 8, delay & 255])


def sample(codes=None, macros=None):
    codes, macros = codes or {}, macros or {}
    out = ["\ufeff[Mouse]", "ProfileName=My Profile", "DPIOffOnFlagValue=03", "XYSetting1ValueX=000B",
           "XYSetting2ValueX=009F", "CurrentDPILevelValue=01", "DPILevelIndication0Valuer=FF0000",
           "PollingRateValue=010000", "LiftDetectionValue=01", "Lighting1ModeValue=080000", "PowerDownTime=5"]
    for slot, b in enumerate(psf.SLOTS):
        code = codes.get(b) or ("301002" if b == 10 else bytes(p.action_code(p.DEFAULT_BUTTONS[b], b)).hex())
        name, recs = macros.get(b, ("", []))
        out += [f"Key{slot}Value={code}", f"\tMacroKey{slot}Name={name}", f"\t\tMacroActionNum={len(recs)}",
                f"\t\tAllAction={(b''.join(recs)).ljust(64, bytes(1)).hex()}"]
    return "\r\n".join(out)


class Psf(unittest.TestCase):
    def test_buttons_land_on_the_right_slots(self):
        _, prof, warnings = psf.parse(sample({7: "700016", 11: "80cd00", 5: "700305"}))
        want = {p.BUTTON_NAMES[b]: a for b, a in p.DEFAULT_BUTTONS.items()}
        want |= {"side7": "s", "edge-back": "play-pause", "side5": "ctrl+shift+b"}
        self.assertEqual(prof["buttons"]["edge-front"], want.pop("edge-front"))
        for name, action in want.items():
            self.assertEqual(p.action_code(prof["buttons"][name], 1), p.action_code(action, 1), name)
        self.assertEqual(len(warnings), 1)  # the fire key was slowed down

    def test_settings(self):
        name, prof, _ = psf.parse(sample())
        self.assertEqual(name, "My Profile")
        self.assertEqual(prof["dpi"], {"stages": [1200, 16000], "current": 2, "colors": ["#ff0000", "#ffffff"]})
        self.assertEqual((prof["performance"]["polling_rate"], prof["performance"]["lift_off_mm"]), (1000, 1))
        self.assertEqual((prof["lighting"]["mode"], prof["power"]["sleep"]), ("red", 5))

    def test_mouse_loop_macro(self):
        _, prof, _ = psf.parse(sample({11: "901100"}, {11: ("loop", [rec(0xE0, delay=10), rec(0xE0, True)])}))
        self.assertEqual(prof["buttons"]["edge-back"], "macro:loop")
        self.assertEqual(prof["macros"]["loop"]["mode"], "hold")
        self.assertEqual(p.macro_events(prof["macros"]["loop"]["steps"]), [0x10, 30, 1, 0x90, 30, 1])

    def test_missing_release_is_added(self):
        steps = psf.macro_steps(rec(0xA0) + rec(0x41, delay=300) + rec(0xA0, True))
        self.assertEqual(steps, ["down:shift", "down:a@300", "up:shift", "up:a"])

    def test_unknown_macro_key_disables_button(self):
        _, prof, warnings = psf.parse(sample({5: "902201"}, {5: ("x", [rec(0xE7)])}))
        self.assertEqual(prof["buttons"]["side5"], "disable")
        self.assertTrue(any("side5" in w for w in warnings))

    def test_every_action_round_trips(self):
        for a in [*p.MOUSE_MASK, *p.CONSUMER, *p.SHORTCUTS, "dpi-cycle", "disable", "fire:16:2", "dpi-lock:400",
                  "shift", "consumer:0x1234", "raw:99,01,02"]:
            code = bytes(p.action_code(a, 1))
            self.assertEqual(bytes(p.action_code(psf.action_name(code), 1)), code, a)

    def test_import_keeps_existing_and_is_private(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(profile, "PROFILE_DIR", Path(t)):
            f = Path(t) / "a.psf"
            f.write_bytes(sample().encode("utf-16-le"))
            self.assertEqual([psf.import_file(f)[0] for _ in range(2)], ["My-Profile", "My-Profile-2"])
            self.assertEqual(stat.S_IMODE(os.stat(Path(t) / "My-Profile.toml").st_mode), 0o600)

    def test_rejects_other_files(self):
        with self.assertRaises(psf.PsfError):
            psf.parse("hello")


if __name__ == "__main__":
    unittest.main()
