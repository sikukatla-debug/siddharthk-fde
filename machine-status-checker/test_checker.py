import unittest
from unittest.mock import patch

from checker import FLEET, TIMEOUT_MS, Machine, check, poll


class PollTests(unittest.TestCase):
    @patch("checker.sleep")
    def test_late_reply_stops_at_deadline(self, sleep):
        late = Machine("Press", TIMEOUT_MS + 1, "running")
        self.assertEqual(check(late), "timeout")
        sleep.assert_called_once_with(TIMEOUT_MS / 1000)

    @patch("checker.sleep")
    def test_reply_at_deadline_counts(self, sleep):
        self.assertEqual(check(Machine("Fan", TIMEOUT_MS, "stopped")), "stopped")

    def test_both_modes_keep_results_in_fleet_order(self):
        for workers in (1, 3):
            with self.subTest(workers=workers):
                self.assertEqual(
                    poll(FLEET, workers),
                    ["running", "stopped", "timeout", "running"],
                )


if __name__ == "__main__":
    unittest.main()
