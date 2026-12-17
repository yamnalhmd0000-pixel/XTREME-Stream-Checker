"""Synthetic regression tests for bounded TS signature inspection."""
import unittest
from stream_checker import detect, inspect_ts_sample


class TSBoundaryTests(unittest.TestCase):
    def test_exact_three_packets(self):
        packet = bytes([0x47, 0x01, 0x00, 0x10]) + bytes(184)
        for offset in (0, 1, 187):
            with self.subTest(offset=offset):
                sample = bytes(offset) + packet * 3
                self.assertEqual(detect(sample), "MPEG-TS")
                self.assertEqual(inspect_ts_sample(sample)["complete_packets"], 3)

    def test_two_packets_not_enough(self):
        packet = bytes([0x47, 0x01, 0x00, 0x10]) + bytes(184)
        self.assertEqual(detect(packet * 2), "unknown")
        self.assertIsNone(inspect_ts_sample(packet * 2))
