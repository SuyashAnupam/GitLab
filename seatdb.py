"""Seat booking stored in SQLite, so separate processes can share it safely."""

import sqlite3

from seats import SeatError

SCHEMA = (
    "CREATE TABLE IF NOT EXISTS seats (name TEXT PRIMARY KEY)",
    # The primary key on seat is what makes double booking impossible.
    """CREATE TABLE IF NOT EXISTS claims (
        seat TEXT PRIMARY KEY REFERENCES seats (name),
        user TEXT NOT NULL
    )""",
)


class SeatDatabase:
    """Tracks seats and who has claimed them in a SQLite file."""

    def __init__(self, path, seats=()):
        # isolation_level=None commits each statement as soon as it runs.
        self._db = sqlite3.connect(path, isolation_level=None)
        self._db.execute("PRAGMA foreign_keys = ON")
        for statement in SCHEMA:
            self._db.execute(statement)
        for seat in seats:
            self._db.execute("INSERT OR IGNORE INTO seats VALUES (?)", (seat,))

    def close(self):
        self._db.close()

    def available(self):
        """Return the free seats in sorted order."""
        rows = self._db.execute(
            "SELECT name FROM seats WHERE name NOT IN (SELECT seat FROM claims) ORDER BY name"
        )
        return [name for (name,) in rows]

    def hold(self, seat, user):
        """Reserve a free seat for a user while they pay."""
        try:
            self._db.execute("INSERT INTO claims (seat, user) VALUES (?, ?)", (seat, user))
        except sqlite3.IntegrityError:
            raise SeatError(f"seat {seat} is taken or does not exist") from None
