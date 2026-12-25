"""Count the lines, words and characters in a text file."""

import sys


def count(text):
    """Return (lines, words, characters) for the given text."""
    return len(text.splitlines()), len(text.split()), len(text)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python wordcount.py <file>")
    with open(sys.argv[1], encoding="utf-8") as file:
        lines, words, characters = count(file.read())
    print(f"{lines} lines, {words} words, {characters} characters")


if __name__ == "__main__":
    main()
