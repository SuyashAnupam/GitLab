"""Show how many commits the current Git repository has per day, author and more."""

import argparse
import json
import subprocess
import sys
from collections import Counter
from datetime import date, timedelta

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


def longest_streak(days):
    """Return the longest run of consecutive days, given YYYY-MM-DD strings."""
    dates = {date.fromisoformat(day) for day in days}
    best = 0
    for start in dates:
        if start - timedelta(days=1) in dates:
            continue
        length = 1
        while start + timedelta(days=length) in dates:
            length += 1
        best = max(best, length)
    return best


def chart(rows, width=40):
    """Return one line per (name, count) pair, with bars scaled to fit width."""
    if not rows:
        return []
    longest = max(len(name) for name, _ in rows)
    largest = max(total for _, total in rows)
    return [
        f"{name:<{longest}}  {'#' * max(1, total * width // largest)} {total}"
        for name, total in rows
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--by", choices=FORMATS, default="day",
                        help="what to group commits by (default: day)")
    parser.add_argument("--since", metavar="DATE",
                        help="only count commits after this date, such as \"1 week ago\"")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--chart", action="store_true",
                        help="show the counts as a bar chart")
    output.add_argument("--streak", action="store_true",
                        help="show the longest run of days with a commit")
    output.add_argument("--json", action="store_true",
                        help="print the counts as JSON")
    args = parser.parse_args(argv)

    if args.streak:
        print(f"longest streak: {longest_streak(git_log('%as', args.since))} day(s)")
        return

    values = git_log(FORMATS[args.by], args.since, DATE_FORMATS.get(args.by, "short"))
    rows = tally(values, args.by)
    if args.json:
        print(json.dumps(dict(rows), indent=2, ensure_ascii=False))
    elif args.chart:
        print("\n".join(chart(rows)))
    else:
        for name, total in rows:
            print(f"{name}: {total}")


if __name__ == "__main__":
    main()
