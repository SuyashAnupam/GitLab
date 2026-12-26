"""Count the lines, words and characters in a text file."""

import sys


def count(text):
    """Return (lines, words, characters) for the given text."""
    return len(text.splitlines()), len(text.split()), len(text)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python wordcount.py <file>")
    try:
        with open(sys.argv[1], encoding="utf-8") as file:
            text = file.read()
    except (OSError, UnicodeDecodeError) as error:
        sys.exit(f"cannot read {sys.argv[1]}: {error}")
    lines, words, characters = count(text)
    print(f"{lines} lines, {words} words, {characters} characters")


if __name__ == "__main__":
    main()
