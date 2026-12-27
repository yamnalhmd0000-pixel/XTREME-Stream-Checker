"""Deterministic deadline tests using synthetic response objects only."""
import unittest
from unittest.mock import Mock, patch
from stream_checker import read_with_budget


class ReadBudgetTests(unittest.TestCase):
    def test_expired_budget_does_not_read(self):
        response = Mock()
        with patch("stream_checker.time.monotonic", return_value=10):
            with self.assertRaises(TimeoutError):
                read_with_budget(response, 8, 10)
        response.read1.assert_not_called()

    def test_read_uses_remaining_budget(self):
        response = Mock()
        response.read1.return_value = b"synthetic"
        with patch("stream_checker.time.monotonic", side_effect=[8, 9]):
            self.assertEqual(read_with_budget(response, 9, 10), b"synthetic")
        response.fp.raw._sock.settimeout.assert_called_once_with(2)
        response.read1.assert_called_once_with(9)

    def test_late_read_is_rejected(self):
        response = Mock()
        response.read1.return_value = b"synthetic"
        with patch("stream_checker.time.monotonic", side_effect=[8, 10]):
            with self.assertRaises(TimeoutError):
                read_with_budget(response, 9, 10)
