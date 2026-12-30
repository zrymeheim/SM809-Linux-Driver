import copy
import tomllib
import unittest

from sm809 import profile
from sm809 import protocol as p


def packets(**buttons):
    prof = copy.deepcopy(tomllib.loads(profile.default_text()))
    prof["buttons"].update({k.replace("_", "-"): v for k, v in buttons.items()})
    return profile.button_packets(prof, lambda: 0, wheel=False)


# edge-front is slot 5 of the first packet: 4 header bytes, 3 bytes per slot.
def edge_front(pkts):
    return list(pkts[0][4 + 15:4 + 18])


class Autoclick(unittest.TestCase):
    def test_hold(self):
        pkts = packets(edge_front="autoclick:left:60:hold")
        self.assertEqual(edge_front(pkts), [0x90, 0x11, 0])
        self.assertEqual(list(pkts[-1][6:12]), [0x10, 30, 1, 0x90, 30, 1])

    def test_count(self):
        self.assertEqual(edge_front(packets(edge_front="autoclick:left:60:2")), [0x90, 0x21, 2])

    def test_plain_fire_still_available(self):
        pkts = packets(edge_front="fire:16:2")
        self.assertEqual((edge_front(pkts), len(pkts)), ([0x30, 16, 2], 2))

    def test_toggle_uses_macro(self):
        pkts = packets(edge_front="autoclick:left:100:toggle")
        self.assertEqual(edge_front(pkts), [0x90, 0x41, 0])
        self.assertEqual(list(pkts[-1][6:12]), [0x10, 30, 1, 0x90, 70, 1])

    def test_right_and_slow_use_macro(self):
        self.assertEqual(edge_front(packets(edge_front="autoclick:right:50:hold")), [0x90, 0x11, 0])
        self.assertEqual(edge_front(packets(edge_front="autoclick:left:1000:7")), [0x90, 0x21, 7])

    def test_several_do_not_share_memory(self):
        pkts = packets(edge_front="autoclick:left:100:toggle", side1="autoclick:right:100:toggle")
        self.assertEqual({pkt[5] for pkt in pkts if pkt[0] == p.CMD_MACRO_DATA}, {1, 2})

    def test_invalid(self):
        for bad in ("autoclick:left:9:hold", "autoclick:left:5001:hold", "autoclick:back:50:hold",
                    "autoclick:left:50:0", "autoclick:left:50:256", "autoclick:left:5:toggle", "autoclick:"):
            with self.assertRaises(p.ProtocolError, msg=bad):
                p.compile_autoclick(bad)

    def test_first_write_flag_defaults_off(self):
        self.assertFalse(profile.DEFAULT_SETTINGS["overwrite_ok"])


if __name__ == "__main__":
    unittest.main()
