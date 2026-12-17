import unittest
from unittest.mock import patch, MagicMock
from stream_checker import check

class FragmentationTests(unittest.TestCase):
    def sample(self, chunks):
        response = MagicMock()
        response.status = 200
        pending = list(chunks)
        def read1(size):
            if not pending:
                return b""
            chunk = pending.pop(0)
            if len(chunk) > size:
                pending.insert(0, chunk[size:])
            return chunk[:size]
        response.read1.side_effect = read1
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

    def test_ts_alignment_diagnostics(self):
        packet = b"\x47" + bytes(187)
        result = self.sample([b"abc" + packet * 3 + bytes(188) + b"tail"])
        self.assertEqual(result["ts_sample"], {
            "complete_packets": 4, "sync_losses": 1, "trailing_bytes": 4,
            "continuity": {"continuity_errors": 0, "duplicate_packets": 0,
                           "invalid_packets": 4, "discontinuities": 0}})

    def test_ts_partial_packet(self):
        packet = b"\x47" + bytes(187)
        result = self.sample([packet * 2 + b"\x47"])
        self.assertEqual(result["ts_sample"], {
            "complete_packets": 2, "sync_losses": 0, "trailing_bytes": 1,
            "continuity": {"continuity_errors": 0, "duplicate_packets": 0,
                           "invalid_packets": 2, "discontinuities": 0}})

    def test_ts_continuity_integration(self):
        def packet(cc):
            return bytes((0x47, 0, 100, 0x10 | cc)) + bytes(184)
        result = self.sample([packet(0) + packet(2) + packet(2)])
        self.assertEqual(result["ts_sample"]["continuity"], {
            "continuity_errors": 1, "duplicate_packets": 1,
            "invalid_packets": 0, "discontinuities": 0})

    def test_ts_late_gap_and_sample_cap(self):
        def packet(cc):
            return bytes((0x47, 0, 100, 0x10 | (cc % 16))) + bytes(184)
        result = self.sample([packet(0) + packet(1) + packet(2),
                              b"".join(packet(i) for i in range(4, 60))])
        self.assertEqual(result["sample_bytes"], 8192)
        self.assertEqual(result["ts_sample"]["complete_packets"], 43)
        self.assertEqual(result["ts_sample"]["continuity"]["continuity_errors"], 1)
