import unittest
from unittest.mock import patch, MagicMock
from stream_checker import check

class FragmentationTests(unittest.TestCase):
    def sample(self, chunks):
        response = MagicMock()
        response.status = 200
        response.read1.side_effect = chunks
        response.__enter__.return_value = response
        with patch("stream_checker.urlopen", return_value=response):
            return check("http://127.0.0.1/synthetic")
    def test_fragmented_hls(self):
        self.assertEqual(self.sample([b"#EXTM3U\n", b"#EXT-X-VERSION:3\n", b""])["format"], "HLS")
    def test_fragmented_ts(self):
        packet = b"\x47" + bytes(187)
        self.assertEqual(self.sample([packet[:20], packet[20:], packet, packet])["format"], "MPEG-TS")
    def test_plain_playlist(self):
        self.assertEqual(self.sample([b"#EXTM3U\n", b"channel\n", b""])["format"], "M3U")
    def test_invalid_timeout(self):
        with patch("stream_checker.urlopen") as request:
            for timeout in (0, -1, 121, float("nan")):
                self.assertEqual(check("http://127.0.0.1", timeout)["error"], "ValueError")
            request.assert_not_called()
