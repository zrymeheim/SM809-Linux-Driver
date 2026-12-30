import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

from sm809 import apply, profile
from sm809 import protocol as p


class FakeMouse:
    """Applies DPI, rate and lighting commands like the firmware; can drop some."""

    def __init__(self, drop=0, silent=False):
        self.drop, self.silent, self.n, self.sent = drop, silent, 0, []
        self.state = {"dpi_stage": 1, "polling_rate": 125, "lighting": "off"}

    def seq(self):
        self.n = (self.n + 1) % 256
        return self.n

    def command(self, x):
        self.sent.append(x[0])
        if self.drop:
            self.drop -= 1
        elif x[0] == p.CMD_DPI:
            self.state["dpi_stage"] = x[4] + 1
        elif x[0] == p.CMD_RATE:
            self.state["polling_rate"] = p.RATE_NAMES[x[4]]
        elif x[0] == p.CMD_LIGHTING:
            self.state["lighting"] = p.LIGHT_NAMES[x[5]]

    def status(self):
        return None if self.silent else dict(self.state)


class Apply(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        patch = mock.patch.object(apply, "SENT_FILE", Path(t.name) / "sent")
        patch.start()
        self.addCleanup(patch.stop)
        self.prof = tomllib.loads(profile.default_text())

    def build(self, dev):
        return lambda names: profile.compile_sections(self.prof, dev.seq, only=names, wheel=False)

    def run_all(self, dev, names=profile.SECTIONS):
        return apply.send_checked(dev, self.prof, self.build(dev), names)

    def test_confirms(self):
        dev = FakeMouse()
        self.assertEqual(self.run_all(dev), (["dpi", "performance", "lighting"], []))
        self.assertEqual(dev.sent.count(p.CMD_DPI), 2)  # nothing resent

    def test_resends_only_what_was_dropped(self):
        dev = FakeMouse(drop=2)  # both DPI packets
        self.assertEqual(self.run_all(dev)[1], [])
        self.assertEqual((dev.sent.count(p.CMD_DPI), dev.sent.count(p.CMD_RATE)), (4, 1))

    def test_reports_failure(self):
        self.assertEqual(self.run_all(FakeMouse(drop=999))[1], ["dpi", "performance", "lighting"])
        self.assertEqual(self.run_all(FakeMouse(silent=True))[1], ["dpi", "performance", "lighting"])

    def test_buttons_alone_cannot_be_checked(self):
        self.assertEqual(self.run_all(FakeMouse(), ["buttons"]), ([], []))

    def test_switching_skips_same_buttons(self):
        dev = FakeMouse()
        apply.send(dev, self.build(dev)(None), skip_same_buttons=True)
        self.assertIn(p.CMD_BUTTONS, dev.sent)
        dev.sent.clear()
        apply.send(dev, self.build(dev)(None), skip_same_buttons=True)
        self.assertNotIn(p.CMD_BUTTONS, dev.sent)
        self.assertIn(p.CMD_DPI, dev.sent)
        self.prof["buttons"]["side1"] = "a"
        dev.sent.clear()
        apply.send(dev, self.build(dev)(None), skip_same_buttons=True)
        self.assertIn(p.CMD_BUTTONS, dev.sent)

    def test_failed_buttons_are_not_remembered(self):
        dev = FakeMouse()
        with mock.patch.object(dev, "command", side_effect=OSError), self.assertRaises(OSError):
            apply.send(dev, self.build(dev)(["buttons"]))
        self.assertFalse(apply.SENT_FILE.exists())


if __name__ == "__main__":
    unittest.main()
