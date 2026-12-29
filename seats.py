"""A small in-memory model of seat booking."""


class SeatError(Exception):
    """Raised when a seat action is not allowed."""


class SeatMap:
    """Tracks which seats are free and which are held by a user."""

    def __init__(self, seats):
        self._seats = set(seats)
        self._holds = {}

    def available(self):
        """Return the free seats in sorted order."""
        return sorted(self._seats - self._holds.keys())

    def hold(self, seat, user):
        """Reserve a free seat for a user while they pay."""
        self._check_free(seat)
        self._holds[seat] = user

    def _check_free(self, seat):
        if seat not in self._seats:
            raise SeatError(f"no such seat: {seat}")
        if seat in self._holds:
            raise SeatError(f"seat {seat} is taken")
