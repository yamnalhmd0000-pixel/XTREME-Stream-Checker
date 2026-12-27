"""Offline input validation / التحقق من المدخلات دون اتصال.

Invalid budgets and non-HTTP protocols must never initiate network access.
يجب رفض المهلات غير الصالحة والبروتوكولات الأخرى قبل أي اتصال.
"""
import unittest
from unittest.mock import patch
from stream_checker import check


class InputValidationTests(unittest.TestCase):
    def test_invalid_timeouts_never_open_connection(self):
        for timeout in (0, -1, 121, float("nan"), float("inf"), -float("inf")):
            with self.subTest(timeout=timeout), patch("stream_checker.urlopen") as opener:
                self.assertEqual(check("http://127.0.0.1/synthetic", timeout),
                                 {"error": "ValueError"})
                opener.assert_not_called()

    def test_unsupported_protocols_never_open_connection(self):
        for url in ("file:///synthetic", "ftp://127.0.0.1/synthetic",
                    "data:text/plain,synthetic", "/synthetic"):
            with self.subTest(url=url), patch("stream_checker.urlopen") as opener:
                self.assertEqual(check(url), {"error": "ValueError"})
                opener.assert_not_called()
