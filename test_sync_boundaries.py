"""Synthetic boundary tests; no network or credentials."""
import unittest
from stream_checker import detect, inspect_ts_sample

class SyncBoundaryTests(unittest.TestCase):
    def test_three_sync_bytes_at_minimum_length(self):
        data = bytearray(377)
        for i in (0, 188, 376):
            data[i] = 0x47
        self.assertEqual(detect(data), "MPEG-TS")
        self.assertEqual(inspect_ts_sample(data)["complete_packets"], 2)

    def test_last_possible_alignment(self):
        data = bytearray(564)
        for i in (187, 375, 563):
            data[i] = 0x47
        self.assertEqual(detect(data), "MPEG-TS")

    def test_two_sync_bytes_are_insufficient(self):
        data = bytearray(376)
        data[0] = data[188] = 0x47
        self.assertEqual(detect(data), "unknown")
        self.assertIsNone(inspect_ts_sample(data))
