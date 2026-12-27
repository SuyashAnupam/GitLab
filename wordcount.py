"""Count the lines, words and characters in a text file."""

import argparse
import json
import re
import sys
from collections import Counter

COMMON_WORDS = frozenset(
    "a an and are as at be by for from in is it of on or that the this to was with".split()
)


def count(text):
    """Return (lines, words, characters) for the given text."""
    return len(text.splitlines()), len(text.split()), len(text)


def top_words(text, limit, skip=()):
    """Return the most common words as (word, count) pairs, ignoring case.

    Words in skip are left out.
    """
    words = re.findall(r"\w+(?:'\w+)*", text.lower())
    return Counter(word for word in words if word not in skip).most_common(limit)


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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", default=["-"],
                        help="text files to count (default: standard input)")
    parser.add_argument("--top", type=int, default=0, metavar="N",
                        help="also show the N most common words")
    parser.add_argument("--skip-common", action="store_true",
                        help="leave words like \"the\" and \"and\" out of --top")
    parser.add_argument("--json", action="store_true",
                        help="print the results as JSON")
    args = parser.parse_args(argv)
    if args.top < 0:
        parser.error("--top must be 0 or more")

    skip = COMMON_WORDS if args.skip_common else ()
    if args.json:
        results = []
        for path in args.files:
            text = read(path)
            lines, words, characters = count(text)
            results.append({
                "file": path,
                "lines": lines,
                "words": words,
                "characters": characters,
                "top": dict(top_words(text, args.top, skip)),
            })
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return

    totals = [0, 0, 0]
    for path in args.files:
        text = read(path)
        lines, words, characters = count(text)
        totals = [a + b for a, b in zip(totals, (lines, words, characters))]
        print(f"{path}: {lines} lines, {words} words, {characters} characters")
        for word, total in top_words(text, args.top, skip):
            print(f"  {word}: {total}")
    if len(args.files) > 1:
        lines, words, characters = totals
        print(f"total: {lines} lines, {words} words, {characters} characters")


if __name__ == "__main__":
    main()
