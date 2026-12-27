import os
import tempfile
import unittest

from commitstats import git_log, tally


class TallyTests(unittest.TestCase):
    def test_days_are_in_date_order(self):
        days = ["2026-12-26", "2026-12-25", "2026-12-26"]
        self.assertEqual(tally(days, "day"), [("2026-12-25", 1), ("2026-12-26", 2)])

    def test_authors_are_ordered_by_commit_count(self):
        authors = ["Asha", "Ravi", "Ravi"]
        self.assertEqual(tally(authors, "author"), [("Ravi", 2), ("Asha", 1)])

    def test_no_commits(self):
        self.assertEqual(tally([], "day"), [])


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
