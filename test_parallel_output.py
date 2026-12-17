"""Offline regression test for completion-order CLI output."""
import concurrent.futures
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import stream_checker


class ParallelOutputTests(unittest.TestCase):
    def test_completed_results_keep_original_input_numbers(self):
        first = concurrent.futures.Future()
        second = concurrent.futures.Future()
        first.set_result({"error": "timeout"})
        second.set_result({"status": 200})
        output = io.StringIO()
        with patch("sys.argv", ["stream_checker.py", "http://first.invalid",
                                "http://second.invalid"]), \
             patch.object(stream_checker.concurrent.futures, "ThreadPoolExecutor") as executor, \
             patch.object(stream_checker.concurrent.futures, "wait",
                          side_effect=[({second}, {first}), ({first}, set())]) as completed, \
             redirect_stdout(output):
            pool = executor.return_value.__enter__.return_value
            pool.submit.side_effect = [first, second]
            stream_checker.main()
        self.assertEqual(completed.call_count, 2)
        self.assertEqual(completed.call_args.kwargs["return_when"],
                         concurrent.futures.FIRST_COMPLETED)
        self.assertEqual([json.loads(line) for line in output.getvalue().splitlines()],
                         [{"input": 2, "status": 200},
                          {"input": 1, "error": "timeout"}])
        self.assertEqual(pool.submit.call_count, 2)

    def test_pending_window_is_bounded(self):
        futures = [concurrent.futures.Future() for _ in range(20)]
        for future in futures:
            future.set_result({"status": 200})
        output = io.StringIO()
        sizes = []
        def finish_one(pending, *, return_when):
            sizes.append(len(pending))
            self.assertEqual(return_when, concurrent.futures.FIRST_COMPLETED)
            first = next(iter(pending))
            return {first}, set(pending) - {first}
        with patch("sys.argv", ["stream_checker.py", "--workers", "3"] +
                   ["http://synthetic.invalid"] * 20), \
             patch.object(stream_checker.concurrent.futures, "ThreadPoolExecutor") as executor, \
             patch.object(stream_checker.concurrent.futures, "wait", side_effect=finish_one), \
             redirect_stdout(output):
            pool = executor.return_value.__enter__.return_value
            pool.submit.side_effect = futures
            stream_checker.main()
        self.assertEqual(max(sizes), 3)
        self.assertEqual(pool.submit.call_count, 20)
        self.assertEqual(sorted(json.loads(line)["input"] for line in
                                output.getvalue().splitlines()), list(range(1, 21)))


if __name__ == "__main__":
    unittest.main()
