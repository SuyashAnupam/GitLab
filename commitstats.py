"""Show how many commits the current Git repository has per day."""

import subprocess
from collections import Counter


def git_log(fmt):
    """Return one line of git log output per commit, in the given format."""
    command = ["git", "log", f"--format={fmt}"]
    result = subprocess.run(command, capture_output=True, encoding="utf-8", check=True)
    return result.stdout.splitlines()


def tally(values):
    """Return (value, count) pairs in order."""
    return sorted(Counter(values).items())


def main():
    for name, total in tally(git_log("%as")):
        print(f"{name}: {total}")


if __name__ == "__main__":
    main()
