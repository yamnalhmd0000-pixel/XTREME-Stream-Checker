"""Synthetic error privacy tests / اختبارات خصوصية أخطاء الاتصال.
A connection failure does not establish subscription expiration.
فشل الاتصال لا يثبت انتهاء الاشتراك.
"""
import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from stream_checker import check


class ErrorPrivacyTests(unittest.TestCase):
    def test_http_error_closes_body_without_exposing_url(self):
        url = "http://127.0.0.1/synthetic-secret"
        body = io.BytesIO(b"synthetic-private-body")
        error = HTTPError(url, 403, "synthetic-private-message", {}, body)
        with patch("stream_checker.urlopen", side_effect=error):
            self.assertEqual(check(url), {"error": "HTTPError", "status": 403})
        self.assertTrue(body.closed)

    def test_connection_error_does_not_expose_reason(self):
        with patch("stream_checker.urlopen",
                   side_effect=URLError("synthetic-private-reason")):
            self.assertEqual(check("http://127.0.0.1/synthetic"),
                             {"error": "connection_error"})

    def test_wrapped_timeout_is_not_subscription_expiry(self):
        with patch("stream_checker.urlopen",
                   side_effect=URLError(TimeoutError("synthetic"))):
            self.assertEqual(check("http://127.0.0.1/synthetic"),
                             {"error": "timeout"})

    def test_late_http_error_is_timeout_and_closes_body(self):
        # Exhausted budget takes precedence / المهلة المنتهية لها الأولوية.
        url = "http://127.0.0.1/synthetic"
        body = io.BytesIO(b"synthetic")
        error = HTTPError(url, 503, "synthetic", {}, body)
        with patch("stream_checker.time.monotonic", side_effect=[0, 8]), \
             patch("stream_checker.urlopen", side_effect=error):
            self.assertEqual(check(url), {"error": "timeout"})
        self.assertTrue(body.closed)

    def test_late_connection_error_is_timeout(self):
        with patch("stream_checker.time.monotonic", side_effect=[0, 9]), \
             patch("stream_checker.urlopen", side_effect=URLError("synthetic")):
            self.assertEqual(check("http://127.0.0.1/synthetic"),
                             {"error": "timeout"})
