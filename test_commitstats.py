import os
import tempfile
import unittest

from commitstats import chart, git_log, longest_streak, tally


class TallyTests(unittest.TestCase):
    def test_days_are_in_date_order(self):
        days = ["2026-12-26", "2026-12-25", "2026-12-26"]
        self.assertEqual(tally(days, "day"), [("2026-12-25", 1), ("2026-12-26", 2)])

    def test_authors_are_ordered_by_commit_count(self):
        authors = ["Asha", "Ravi", "Ravi"]
        self.assertEqual(tally(authors, "author"), [("Ravi", 2), ("Asha", 1)])

    def test_weekdays_start_on_monday(self):
        days = ["Sunday", "Friday", "Monday", "Friday"]
        self.assertEqual(tally(days, "weekday"),
                         [("Monday", 1), ("Friday", 2), ("Sunday", 1)])

    def test_hours_are_in_clock_order(self):
        self.assertEqual(tally(["19:00", "09:00"], "hour"), [("09:00", 1), ("19:00", 1)])

    def test_no_commits(self):
        self.assertEqual(tally([], "day"), [])


class ChartTests(unittest.TestCase):
    def test_bars_are_scaled_and_aligned(self):
        self.assertEqual(chart([("a", 2), ("bcd", 4)], width=10),
                         ["a    ##### 2", "bcd  ########## 4"])

    def test_small_counts_still_get_a_bar(self):
        self.assertEqual(chart([("a", 1), ("b", 100)], width=10)[0], "a  # 1")

    def test_no_rows(self):
        self.assertEqual(chart([]), [])


class StreakTests(unittest.TestCase):
    def test_finds_longest_run(self):
        days = ["2026-09-23", "2026-12-25", "2026-12-26", "2026-12-27", "2026-12-26"]
        self.assertEqual(longest_streak(days), 3)

    def test_run_crosses_a_new_year(self):
        self.assertEqual(longest_streak(["2027-01-01", "2026-12-31"]), 2)

    def test_no_days(self):
        self.assertEqual(longest_streak([]), 0)


class GitLogTests(unittest.TestCase):
    def test_outside_a_repository_exits_with_message(self):
        start = os.getcwd()
        with tempfile.TemporaryDirectory() as folder:
            os.chdir(folder)
            try:
                with self.assertRaises(SystemExit) as caught:
                    git_log("%as")
            finally:
                os.chdir(start)
        self.assertIn("git log failed", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
