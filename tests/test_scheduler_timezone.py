import unittest
from datetime import datetime

from bot.scheduler.deadline_checker import get_scheduler_timezone


class SchedulerTimezoneTests(unittest.TestCase):
    def test_get_scheduler_timezone_matches_system_local_timezone(self) -> None:
        self.assertEqual(
            str(get_scheduler_timezone()),
            str(datetime.now().astimezone().tzinfo),
        )


if __name__ == "__main__":
    unittest.main()
