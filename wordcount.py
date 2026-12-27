"""Count the lines, words and characters in a text file."""

import argparse
import re
import sys
from collections import Counter


def count(text):
    """Return (lines, words, characters) for the given text."""
    return len(text.splitlines()), len(text.split()), len(text)


def top_words(text, limit):
    """Return the most common words as (word, count) pairs, ignoring case."""
    words = re.findall(r"\w+(?:'\w+)*", text.lower())
    return Counter(words).most_common(limit)


def read(path):
    """Return the text of a file, or exit with a message if it is unreadable.

    A path of "-" reads from standard input.
    """
    try:
        if path == "-":
            return sys.stdin.read()
        with open(path, encoding="utf-8") as file:
            return file.read()
    except (OSError, UnicodeDecodeError) as error:
        sys.exit(f"cannot read {path}: {error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", default=["-"],
                        help="text files to count (default: standard input)")
    parser.add_argument("--top", type=int, default=0, metavar="N",
                        help="also show the N most common words")
    args = parser.parse_args()
    if args.top < 0:
        parser.error("--top must be 0 or more")

    totals = [0, 0, 0]
    for path in args.files:
        text = read(path)
        lines, words, characters = count(text)
        totals = [a + b for a, b in zip(totals, (lines, words, characters))]
        print(f"{path}: {lines} lines, {words} words, {characters} characters")
        for word, total in top_words(text, args.top):
            print(f"  {word}: {total}")
    if len(args.files) > 1:
        lines, words, characters = totals
        print(f"total: {lines} lines, {words} words, {characters} characters")


if __name__ == "__main__":
    main()
