"""Show how many commits the current Git repository has per day or author."""

import argparse
import subprocess
import sys
from collections import Counter

FORMATS = {"day": "%as", "author": "%an"}


def git_log(fmt, since=None):
    """Return one line of git log output per commit, in the given format."""
    command = ["git", "log", f"--format={fmt}"]
    if since:
        command.append(f"--since={since}")
    try:
        result = subprocess.run(command, capture_output=True, encoding="utf-8", check=True)
    except FileNotFoundError:
        sys.exit("git is not installed or not on the PATH")
    except subprocess.CalledProcessError as error:
        sys.exit(f"git log failed: {error.stderr.strip()}")
    return result.stdout.splitlines()


def tally(values, by):
    """Return (value, count) pairs: days in date order, authors by count."""
    counts = Counter(values)
    return sorted(counts.items()) if by == "day" else counts.most_common()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--by", choices=FORMATS, default="day",
                        help="what to group commits by (default: day)")
    parser.add_argument("--since", metavar="DATE",
                        help="only count commits after this date, such as \"1 week ago\"")
    args = parser.parse_args(argv)

    for name, total in tally(git_log(FORMATS[args.by], args.since), args.by):
        print(f"{name}: {total}")


if __name__ == "__main__":
    main()
