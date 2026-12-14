import unittest
from stream_checker import detect

class FormatTests(unittest.TestCase):
    def test_hls(self):
        self.assertEqual(detect(b"#EXTM3U\n#EXT-X-VERSION:3\n"), "HLS")
    def test_m3u(self):
        self.assertEqual(detect(b"#EXTM3U\n"), "M3U")
    def test_ts(self):
        self.assertEqual(detect((b"\x47"+bytes(187))*3), "MPEG-TS")
    def test_unaligned_ts(self):
        self.assertEqual(detect(b"prefix"+(b"\x47"+bytes(187))*3), "MPEG-TS")
    def test_truncated_ts(self):
        self.assertEqual(detect((b"\x47"+bytes(187))*2), "unknown")
    def test_unknown(self):
        self.assertEqual(detect(b"<html>"), "unknown")

if __name__ == "__main__":
    unittest.main()
