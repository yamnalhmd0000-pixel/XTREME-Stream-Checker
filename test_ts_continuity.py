"""Offline synthetic MPEG-TS continuity regression tests."""
import unittest
from ts_continuity import analyze_packets


def packet(cc, pid=256, control=1, flag=0, payload=0):
    header = bytes([0x47, pid >> 8, pid & 255, (control << 4) | cc])
    if control == 2:
        return header + bytes([183, flag]) + bytes(182)
    if control == 3:
        return header + bytes([1, flag]) + bytes([payload]) * 182
    return header + bytes([payload]) * 184


class ContinuityTests(unittest.TestCase):
    def test_wrap_and_independent_pids(self):
        data = packet(15) + packet(7, 257) + packet(0) + packet(8, 257)
        self.assertEqual(analyze_packets(data)["continuity_errors"], 0)

    def test_gap_and_duplicate(self):
        p = packet(3)
        result = analyze_packets(packet(0) + p + p + packet(4))
        self.assertEqual(result["continuity_errors"], 1)
        self.assertEqual(result["duplicate_packets"], 1)

    def test_same_counter_different_payload(self):
        self.assertEqual(analyze_packets(packet(2) + packet(2, payload=1))["continuity_errors"], 1)

    def test_adaptation_only_and_discontinuity(self):
        data = packet(2) + packet(2, control=2) + packet(3) + packet(12, control=3, flag=128)
        result = analyze_packets(data)
        self.assertEqual(result["continuity_errors"], 0)
        self.assertEqual(result["discontinuities"], 1)

    def test_invalid_header_and_partial_tail(self):
        data = packet(0, control=0) + packet(1) + bytes(187)
        self.assertEqual(analyze_packets(data)["invalid_packets"], 1)

    def test_offset_and_null_pid(self):
        data = bytes(17) + packet(0, 8191) + packet(9, 8191) + packet(4)
        self.assertEqual(analyze_packets(data, 17)["continuity_errors"], 0)
        with self.assertRaises(ValueError):
            analyze_packets(data, 188)

    def test_excessive_duplicates_per_pid(self):
        p = packet(3)
        result = analyze_packets(p + p + packet(7, 257) + p + p + packet(4))
        self.assertEqual(result["duplicate_packets"], 3)
        self.assertEqual(result["continuity_errors"], 2)

    def test_duplicate_allowance_resets_on_counter_progress(self):
        p, q = packet(15), packet(0)
        result = analyze_packets(p + p + q + q)
        self.assertEqual(result["duplicate_packets"], 2)
        self.assertEqual(result["continuity_errors"], 0)
