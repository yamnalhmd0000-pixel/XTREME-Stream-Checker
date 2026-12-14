import unittest
from hls_inspect import inspect_playlist

class HLSTests(unittest.TestCase):
    def test_media(self):
        result = inspect_playlist(b"#EXTM3U\n#EXTINF:4.5,\na.ts\n#EXTINF:5,\nb.ts\n#EXT-X-ENDLIST\n")
        self.assertEqual(result, {"kind":"media","segments":2,"duration_seconds":9.5,"endlist":True})
    def test_master(self):
        self.assertEqual(inspect_playlist(b"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1000\nvariant.m3u8")["kind"], "master")
    def test_missing(self):
        self.assertEqual(inspect_playlist(b"#EXTM3U\n#EXTINF:4,")["error"], "missing_segment")
    def test_invalid_duration(self):
        for value in (b"nan", b"inf", b"-1", b"bad"):
            self.assertEqual(inspect_playlist(b"#EXTM3U\n#EXTINF:"+value+b",\na.ts")["error"], "invalid_duration")
    def test_size(self):
        self.assertEqual(inspect_playlist(bytes(65537))["error"], "playlist_too_large")
    def test_no_uri_disclosure(self):
        result = inspect_playlist(b"#EXTM3U\n#EXTINF:4,\nhttps://example.invalid/a.ts?token=synthetic")
        self.assertNotIn("synthetic", str(result))
