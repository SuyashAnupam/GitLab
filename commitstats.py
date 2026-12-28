"""Show how many commits the current Git repository has per day, author and more."""

import argparse
import subprocess
import sys
from collections import Counter

FORMATS = {"day": "%as", "author": "%an", "weekday": "%ad", "hour": "%ad"}
DATE_FORMATS = {"weekday": "format:%A", "hour": "format:%H:00"}
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def git_log(fmt, since=None, date_format="short"):
    """Return one line of git log output per commit, in the given format."""
    command = ["git", "log", f"--format={fmt}", f"--date={date_format}"]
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
    """Return (value, count) pairs: authors by count, the rest in time order."""
    counts = Counter(values)
    if by == "author":
        return counts.most_common()
    if by == "weekday":
        return sorted(counts.items(), key=lambda item: WEEKDAYS.index(item[0]))
    return sorted(counts.items())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--by", choices=FORMATS, default="day",
                        help="what to group commits by (default: day)")
    parser.add_argument("--since", metavar="DATE",
                        help="only count commits after this date, such as \"1 week ago\"")
    args = parser.parse_args(argv)

    values = git_log(FORMATS[args.by], args.since, DATE_FORMATS.get(args.by, "short"))
    for name, total in tally(values, args.by):
        print(f"{name}: {total}")


if __name__ == "__main__":
    main()
