import unittest
from unittest.mock import patch
from stream_checker import check


class Response:
    status = 200

    def __init__(self, chunks):
        self.chunks = list(chunks)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read1(self, size):
        if not self.chunks:
            return b""
        chunk = self.chunks.pop(0)
        if len(chunk) > size:
            self.chunks.insert(0, chunk[size:])
        return chunk[:size]


class HLSIntegrationTests(unittest.TestCase):
    def test_fragmented_playlist(self):
        chunks = [b"#EXTM3U\n#EXT-X-VERSION:3\n",
                  b"#EXTINF:4,\nsegment.ts\n#EXT-X-ENDLIST\n"]
        with patch("stream_checker.urlopen", return_value=Response(chunks)) as opener:
            result = check("http://127.0.0.1/fixture")
        self.assertEqual(result["playlist"]["segments"], 1)
        self.assertTrue(result["playlist"]["endlist"])
        self.assertNotIn("segment.ts", str(result))
        opener.assert_called_once()

    def test_oversized_playlist(self):
        chunks = [b"#EXTM3U\n#EXT-X-VERSION:3\n" + b"x" * 70000]
        with patch("stream_checker.urlopen", return_value=Response(chunks)):
            result = check("http://127.0.0.1/fixture")
        self.assertEqual(result["playlist"]["error"], "playlist_too_large")
        self.assertEqual(result["sample_bytes"], 65537)
