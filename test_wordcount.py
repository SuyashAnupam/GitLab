import unittest

from wordcount import count, read, top_words


class CountTests(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(count(""), (0, 0, 0))

    def test_single_line(self):
        self.assertEqual(count("this is exp4\n"), (1, 3, 13))

    def test_multiple_lines(self):
        self.assertEqual(count("one two\nthree"), (2, 3, 13))


class TopWordsTests(unittest.TestCase):
    def test_ignores_case_and_punctuation(self):
        self.assertEqual(top_words("Git, git! commit", 2), [("git", 2), ("commit", 1)])

    def test_keeps_apostrophes_inside_words(self):
        self.assertEqual(top_words("don't", 1), [("don't", 1)])

    def test_zero_limit(self):
        self.assertEqual(top_words("one two", 0), [])


class ReadTests(unittest.TestCase):
    def test_missing_file_exits_with_message(self):
        with self.assertRaises(SystemExit) as caught:
            read("no-such-file.txt")
        self.assertIn("cannot read no-such-file.txt", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
