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
             patch.object(stream_checker.concurrent.futures, "as_completed",
                          return_value=iter([second, first])) as completed, \
             redirect_stdout(output):
            pool = executor.return_value.__enter__.return_value
            pool.submit.side_effect = [first, second]
            stream_checker.main()
        self.assertEqual(set(completed.call_args.args[0]), {first, second})
        self.assertEqual([json.loads(line) for line in output.getvalue().splitlines()],
                         [{"input": 2, "status": 200},
                          {"input": 1, "error": "timeout"}])
        self.assertEqual(pool.submit.call_count, 2)


if __name__ == "__main__":
    unittest.main()
