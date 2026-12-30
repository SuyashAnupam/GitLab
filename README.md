# GitLab

A small repository for practising Git.

## Files

- `exp4.txt`: sample text file
- `wordcount.py`: counts the lines, words and characters in a text file
- `test_wordcount.py`: tests for the word counter
- `commitstats.py`: counts commits per day, weekday, hour or author
- `test_commitstats.py`: tests for the commit counter
- `seats.py`: in-memory seat booking with holds that expire
- `test_seats.py`: tests for seat booking
- `seatdb.py`: seat booking in SQLite, safe to share between processes
- `test_seatdb.py`: tests for the SQLite version
- `git-cheatsheet.md`: common Git commands

## Usage

```bash
# Count one file or several
python wordcount.py exp4.txt README.md

# Count text from another command
git log --oneline | python wordcount.py

# Also list the 5 most common words
python wordcount.py --top 5 README.md

# Leave out words like "the" and print JSON
python wordcount.py --top 5 --skip-common --json README.md

# Count commits per day, or per author for the last week
python commitstats.py
python commitstats.py --by author --since "1 week ago"

# Chart commits by weekday, and show the longest daily streak
python commitstats.py --by weekday --chart
python commitstats.py --streak

# Run the tests
python -m unittest
```

Booking a seat from Python:

```python
from seats import SeatMap

seats = SeatMap(["A1", "A2", "A3"], hold_seconds=300)
seats.hold_all(["A1", "A2"], "asha")  # reserved for 5 minutes
seats.confirm("A1", "asha")           # booked
seats.release("A2", "asha")           # free again
print(seats.available())              # ['A2', 'A3']
```

`SeatMap` lives in memory, so its lock only protects one running program. To share
seats between programs, keep them in a database file instead:

```python
from seatdb import SeatDatabase

db = SeatDatabase("seats.db", ["A1", "A2", "A3"])
db.hold("A1", "asha")
db.confirm("A1", "asha")
print(db.available())  # ['A2', 'A3']
```

The primary key on `claims.seat` allows only one claim per seat, and each hold is a
single SQL statement, so two programs cannot both take the same seat.
