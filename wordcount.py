"""Count the lines, words and characters in a text file."""

import argparse
import sys


def count(text):
    """Return (lines, words, characters) for the given text."""
    return len(text.splitlines()), len(text.split()), len(text)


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
    args = parser.parse_args()

    for path in args.files:
        lines, words, characters = count(read(path))
        print(f"{path}: {lines} lines, {words} words, {characters} characters")


if __name__ == "__main__":
    main()
