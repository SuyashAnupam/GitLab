"""Seat booking stored in SQLite, so separate processes can share it safely."""

import sqlite3
import time

from seats import SeatError, UnknownSeatError

SCHEMA = (
    "CREATE TABLE IF NOT EXISTS seats (name TEXT PRIMARY KEY)",
    # The primary key on seat is what makes double booking impossible.
    """CREATE TABLE IF NOT EXISTS claims (
        seat TEXT PRIMARY KEY REFERENCES seats (name),
        user TEXT NOT NULL,
        expires_at REAL  -- NULL once the seat is booked
    )""",
)


class SeatDatabase:
    """Tracks seats and who has claimed them in a SQLite file.

    A hold expires after hold_seconds unless it is confirmed first.
    """

    def __init__(self, path, seats=(), hold_seconds=300, clock=time.time):
        self._hold_seconds = hold_seconds
        self._clock = clock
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
            """SELECT name FROM seats WHERE name NOT IN (
                   SELECT seat FROM claims WHERE expires_at IS NULL OR expires_at > ?
               ) ORDER BY name""",
            (self._clock(),),
        )
        return [name for (name,) in rows]

    def hold(self, seat, user):
        """Reserve a free seat for a user while they pay."""
        now = self._clock()
        try:
            # One statement, so no other process can act between check and write.
            # It only replaces an existing claim if that claim has expired.
            result = self._db.execute(
                """INSERT INTO claims (seat, user, expires_at) VALUES (?, ?, ?)
                   ON CONFLICT (seat) DO UPDATE
                   SET user = excluded.user, expires_at = excluded.expires_at
                   WHERE claims.expires_at <= ?""",
                (seat, user, now + self._hold_seconds, now),
            )
        except sqlite3.IntegrityError:
            raise UnknownSeatError(f"no such seat: {seat}") from None
        if result.rowcount == 0:
            raise SeatError(f"seat {seat} is taken")

    def hold_all(self, seats, user):
        """Reserve several seats, or none of them if any is not free."""
        # IMMEDIATE takes the write lock now, so other writers wait their turn.
        self._db.execute("BEGIN IMMEDIATE")
        try:
            for seat in dict.fromkeys(seats):
                self.hold(seat, user)
        except BaseException:
            self._db.execute("ROLLBACK")
            raise
        self._db.execute("COMMIT")

    def confirm(self, seat, user):
        """Turn a user's hold into a booking."""
        self._change_hold("UPDATE claims SET expires_at = NULL", seat, user)

    def release(self, seat, user):
        """Give up a hold so that someone else can take the seat."""
        self._change_hold("DELETE FROM claims", seat, user)

    def bookings(self, user):
        """Return the seats a user has booked, in sorted order."""
        rows = self._db.execute(
            "SELECT seat FROM claims WHERE user = ? AND expires_at IS NULL ORDER BY seat",
            (user,),
        )
        return [seat for (seat,) in rows]

    def _change_hold(self, action, seat, user):
        result = self._db.execute(
            f"{action} WHERE seat = ? AND user = ? AND expires_at > ?",
            (seat, user, self._clock()),
        )
        if result.rowcount == 0:
            raise SeatError(f"{user} is not holding seat {seat}")
