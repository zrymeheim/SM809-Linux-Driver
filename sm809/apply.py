"""Send profile sections to the mouse and check what can be checked.

The mouse acknowledges commands it then drops, so after sending, the status report is
compared with the profile: it covers the DPI stage, polling rate and lighting mode.
Buttons and macros can't be read back.
"""

from __future__ import annotations

import hashlib
import os
import select
from pathlib import Path

from . import profile
from . import protocol as p

# Digest of the buttons last sent, so profile switching can skip them when they are
# the same (they take most of the time). Kept until logout, like the seq counter.
SENT_FILE = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / f"sm809-buttons-{os.getuid()}"
CHECKED = {"dpi": "dpi_stage", "performance": "polling_rate", "lighting": "lighting"}


def _digest(packets: list[bytes]) -> str:
    # Bytes 1 and 3 are the sequence number and the checksum over it.
    return hashlib.sha256(b"".join(x[:1] + x[2:3] + x[4:] for x in packets)).hexdigest()


def forget_buttons():
    SENT_FILE.unlink(missing_ok=True)


def send(dev, sections, skip_same_buttons: bool = False):
    for name, packets in sections:
        if name == "buttons":
            digest = _digest(packets)
            if skip_same_buttons and SENT_FILE.exists() and SENT_FILE.read_text() == digest:
                continue
            forget_buttons()  # stays forgotten if sending fails halfway
        for packet in packets:
            dev.command(packet)
        if name == "buttons":
            SENT_FILE.write_text(digest)


def _fresh_status(dev) -> dict | None:
    fd = getattr(dev, "fd", None)
    while fd is not None and select.select([fd], [], [], 0)[0]:  # drop reports from before the change
        try:
            os.read(fd, 64)
        except BlockingIOError:
            break
    return dev.status()


def mismatched(prof: dict, status: dict, names) -> list[str]:
    want = {"dpi": prof["dpi"]["current"], "performance": prof["performance"]["polling_rate"],
            "lighting": prof["lighting"]["mode"]}
    return [n for n in names if n in CHECKED and status[CHECKED[n]] != want[n]]


def send_checked(dev, prof: dict, compile_, names, tries: int = 3) -> tuple[list[str], list[str]]:
    """Send sections, resending those the mouse doesn't confirm.

    compile_(names) returns fresh packets: a resend needs new sequence numbers.
    Returns (confirmed, not confirmed); sections that can't be checked are in neither.
    """
    names = [n for n in profile.SECTIONS if n in names]
    send(dev, compile_(names))
    check = [n for n in names if n in CHECKED]
    bad = check
    for attempt in range(tries):
        if not check:
            break
        status = _fresh_status(dev)
        bad = mismatched(prof, status, check) if status else check
        if not bad:
            break
        if status and attempt < tries - 1:
            send(dev, compile_(bad))
    return [n for n in check if n not in bad], bad
