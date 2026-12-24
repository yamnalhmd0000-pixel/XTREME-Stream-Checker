"""Offline integration of the real CLI scheduler; no network access."""
import io
import json
import threading
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import stream_checker


class SyntheticBatchTests(unittest.TestCase):
    def test_real_pool_preserves_all_results_and_worker_bound(self):
        lock = threading.Lock()
        active = peak = 0
        rendezvous = threading.Barrier(3)

        def synthetic_check(url, timeout):
            nonlocal active, peak
            index = int(url.rsplit("/", 1)[1])
            with lock:
                active += 1
                peak = max(peak, active)
            try:
                if index < 3:
                    rendezvous.wait(timeout=10)
                return {"status": 200, "sample_bytes": index}
            finally:
                with lock:
                    active -= 1

        urls = ["http://synthetic.invalid/" + str(i) for i in range(300)]
        output = io.StringIO()
        with patch("sys.argv", ["stream_checker.py", "--workers", "3"] + urls), \
             patch.object(stream_checker, "check", side_effect=synthetic_check), \
             redirect_stdout(output):
            stream_checker.main()
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(len(rows), len(urls))
        self.assertEqual(sorted((r["input"], r["sample_bytes"]) for r in rows),
                         [(i + 1, i) for i in range(len(urls))])
        self.assertEqual(peak, 3)
        self.assertNotIn("synthetic.invalid", output.getvalue())


if __name__ == "__main__":
    unittest.main()
