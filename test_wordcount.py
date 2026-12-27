import contextlib
import io
import json
import os
import tempfile
import unittest

from wordcount import COMMON_WORDS, count, main, read, top_words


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

    def test_skips_given_words(self):
        self.assertEqual(top_words("the the branch", 5, COMMON_WORDS), [("branch", 1)])


class ReadTests(unittest.TestCase):
    def test_missing_file_exits_with_message(self):
        with self.assertRaises(SystemExit) as caught:
            read("no-such-file.txt")
        self.assertIn("cannot read no-such-file.txt", str(caught.exception))


class MainTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "sample.txt")
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("one two\n")

    def run_main(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(list(args))
        return output.getvalue()

    def test_total_only_for_several_files(self):
        self.assertNotIn("total:", self.run_main(self.path))
        self.assertIn("total: 2 lines, 4 words, 16 characters",
                      self.run_main(self.path, self.path))

    def test_json_output(self):
        result = json.loads(self.run_main("--json", "--top", "1", self.path))
        self.assertEqual(result, [{"file": self.path, "lines": 1, "words": 2,
                                   "characters": 8, "top": {"one": 1}}])


if __name__ == "__main__":
    unittest.main()
