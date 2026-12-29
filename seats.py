"""A small in-memory model of seat booking."""


class SeatError(Exception):
    """Raised when a seat action is not allowed."""


class SeatMap:
    """Tracks which seats are free and which are held or booked."""

    def __init__(self, seats):
        self._seats = set(seats)
        self._holds = {}
        self._booked = {}

    def available(self):
        """Return the free seats in sorted order."""
        return sorted(self._seats - self._holds.keys() - self._booked.keys())

    def hold(self, seat, user):
        """Reserve a free seat for a user while they pay."""
        self.hold_all([seat], user)

    def hold_all(self, seats, user):
        """Reserve several seats, or none of them if any is not free."""
        seats = list(seats)
        for seat in seats:
            self._check_free(seat)
        for seat in seats:
            self._holds[seat] = user

    def confirm(self, seat, user):
        """Turn a user's hold into a booking."""
        self._check_held(seat, user)
        del self._holds[seat]
        self._booked[seat] = user

    def release(self, seat, user):
        """Give up a hold so that someone else can take the seat."""
        self._check_held(seat, user)
        del self._holds[seat]

    def _check_free(self, seat):
        if seat not in self._seats:
            raise SeatError(f"no such seat: {seat}")
        if seat in self._holds or seat in self._booked:
            raise SeatError(f"seat {seat} is taken")

    def _check_held(self, seat, user):
        if self._holds.get(seat) != user:
            raise SeatError(f"{user} is not holding seat {seat}")
