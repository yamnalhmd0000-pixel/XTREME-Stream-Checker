"""Offline synthetic regression tests; no network access."""
import unittest
from hls_inspect import inspect_playlist


class MasterValidationTests(unittest.TestCase):
    def test_missing_variant(self):
        self.assertEqual(inspect_playlist(b"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1000\n"), {"error": "missing_variant"})

    def test_missing_first_variant(self):
        data = b"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1000\n#EXT-X-STREAM-INF:BANDWIDTH=2000\nvariant.m3u8\n"
        self.assertEqual(inspect_playlist(data), {"error": "missing_variant"})

    def test_valid_variant(self):
        data = b"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1000\nvariant.m3u8\n"
        self.assertEqual(inspect_playlist(data), {"kind": "master", "segments": 0})
