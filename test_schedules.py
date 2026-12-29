"""Run with python3 -m unittest test_schedules."""
import io
import unittest
from contextlib import redirect_stdout

from check import explore, step_locked, step_unsafe


class TransferSchedules(unittest.TestCase):
    def run_search(self, step, count):
        output = io.StringIO()
        with redirect_stdout(output):
            explore(step, count)
        return output.getvalue()

    def test_lock_preserves_balances(self):
        for count in range(1, 5):
            with self.subTest(processes=count):
                self.assertIn("HOLDS in all", self.run_search(step_locked, count))

    def test_race_requires_concurrency(self):
        self.assertIn("HOLDS in all", self.run_search(step_unsafe, 1))
        failure = self.run_search(step_unsafe, 2)
        self.assertIn("BROKEN after", failure)
        self.assertIn("process 0", failure)
        self.assertIn("process 1", failure)
