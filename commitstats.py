"""Show how many commits the current Git repository has per day or author."""

import argparse
import subprocess
from collections import Counter

FORMATS = {"day": "%as", "author": "%an"}


def git_log(fmt):
    """Return one line of git log output per commit, in the given format."""
    command = ["git", "log", f"--format={fmt}"]
    result = subprocess.run(command, capture_output=True, encoding="utf-8", check=True)
    return result.stdout.splitlines()


def tally(values, by):
    """Return (value, count) pairs: days in date order, authors by count."""
    counts = Counter(values)
    return sorted(counts.items()) if by == "day" else counts.most_common()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--by", choices=FORMATS, default="day",
                        help="what to group commits by (default: day)")
    args = parser.parse_args()

    for name, total in tally(git_log(FORMATS[args.by]), args.by):
        print(f"{name}: {total}")


if __name__ == "__main__":
    main()
