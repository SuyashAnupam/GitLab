"""A small in-memory model of seat booking."""

import threading
import time


class SeatError(Exception):
    """Raised when a seat action is not allowed."""


class UnknownSeatError(SeatError):
    """Raised when a seat does not exist."""


class SeatMap:
    """Tracks which seats are free and which are held or booked.

    A hold expires after hold_seconds unless it is confirmed first.
    """

    def __init__(self, seats, hold_seconds=300, clock=time.monotonic):
        self._seats = set(seats)
        self._hold_seconds = hold_seconds
        self._clock = clock
        self._holds = {}  # seat -> (user, time the hold expires)
        self._booked = {}
        self._lock = threading.Lock()

    def available(self):
        """Return the free seats in sorted order."""
        with self._lock:
            self._drop_expired()
            return sorted(self._seats - self._holds.keys() - self._booked.keys())

    def hold(self, seat, user):
        """Reserve a free seat for a user while they pay."""
        self.hold_all([seat], user)

    def hold_all(self, seats, user):
        """Reserve several seats, or none of them if any is not free."""
        with self._lock:
            seats = list(seats)
            self._drop_expired()
            for seat in seats:
                self._check_free(seat)
            for seat in seats:
                self._holds[seat] = (user, self._clock() + self._hold_seconds)

    def confirm(self, seat, user):
        """Turn a user's hold into a booking."""
        with self._lock:
            self._check_held(seat, user)
            del self._holds[seat]
            self._booked[seat] = user

    def release(self, seat, user):
        """Give up a hold so that someone else can take the seat."""
        with self._lock:
            self._check_held(seat, user)
            del self._holds[seat]

    def _drop_expired(self):
        now = self._clock()
        self._holds = {
            seat: (user, expires)
            for seat, (user, expires) in self._holds.items()
            if expires > now
        }

    def _check_free(self, seat):
        if seat not in self._seats:
            raise UnknownSeatError(f"no such seat: {seat}")
        if seat in self._holds or seat in self._booked:
            raise SeatError(f"seat {seat} is taken")

    def _check_held(self, seat, user):
        self._drop_expired()
        holder, _ = self._holds.get(seat, (None, None))
        if holder is None or holder != user:
            raise SeatError(f"{user} is not holding seat {seat}")
