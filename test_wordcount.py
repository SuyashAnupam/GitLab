import unittest

from wordcount import count


class CountTests(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(count(""), (0, 0, 0))

    def test_single_line(self):
        self.assertEqual(count("this is exp4\n"), (1, 3, 13))

    def test_multiple_lines(self):
        self.assertEqual(count("one two\nthree"), (2, 3, 13))


if __name__ == "__main__":
    unittest.main()
