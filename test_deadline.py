"""Deterministic deadline regression tests; no network or wall-clock sleeps."""
import unittest
from unittest.mock import MagicMock, patch
from stream_checker import check


class DeadlineTests(unittest.TestCase):
    def test_connection_exhausts_budget_before_sampling(self):
        response = MagicMock()
        response.__enter__.return_value = response
        with patch("stream_checker.urlopen", return_value=response), patch(
            "stream_checker.time.monotonic", side_effect=[0, 8, 8]
        ):
            self.assertEqual(check("http://127.0.0.1/synthetic", 8),
                             {"error": "timeout"})
        response.read1.assert_not_called()
        response.__exit__.assert_called_once()

    def test_read_exhausts_budget(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.read1.return_value = b"#EXTM3U"
        with patch("stream_checker.urlopen", return_value=response), patch(
            "stream_checker.time.monotonic", side_effect=[0, 1, 1, 2, 9]
        ):
            self.assertEqual(check("http://127.0.0.1/synthetic", 8),
                             {"error": "timeout"})
        response.read1.assert_called_once()
        response.__exit__.assert_called_once()


if __name__ == "__main__":
    unittest.main()
