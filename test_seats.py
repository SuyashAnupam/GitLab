import unittest

from seats import SeatError, SeatMap


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.seats = SeatMap(["A1", "A2", "A3"])

    def test_held_seat_is_not_available(self):
        self.seats.hold("A1", "asha")
        self.assertEqual(self.seats.available(), ["A2", "A3"])

    def test_held_seat_cannot_be_held_again(self):
        self.seats.hold("A1", "asha")
        with self.assertRaises(SeatError):
            self.seats.hold("A1", "ravi")

    def test_unknown_seat_is_rejected(self):
        with self.assertRaises(SeatError):
            self.seats.hold("Z9", "asha")

    def test_confirmed_seat_stays_taken(self):
        self.seats.hold("A1", "asha")
        self.seats.confirm("A1", "asha")
        self.assertEqual(self.seats.available(), ["A2", "A3"])
        with self.assertRaises(SeatError):
            self.seats.hold("A1", "ravi")

    def test_only_the_holder_can_confirm_or_release(self):
        self.seats.hold("A1", "asha")
        with self.assertRaises(SeatError):
            self.seats.confirm("A1", "ravi")
        with self.assertRaises(SeatError):
            self.seats.release("A1", "ravi")

    def test_released_seat_is_available_again(self):
        self.seats.hold("A1", "asha")
        self.seats.release("A1", "asha")
        self.assertEqual(self.seats.available(), ["A1", "A2", "A3"])

    def test_group_hold_takes_all_seats_or_none(self):
        self.seats.hold("A2", "ravi")
        with self.assertRaises(SeatError):
            self.seats.hold_all(["A1", "A2"], "asha")
        self.assertEqual(self.seats.available(), ["A1", "A3"])
        self.seats.hold_all(["A1", "A3"], "asha")
        self.assertEqual(self.seats.available(), [])


if __name__ == "__main__":
    unittest.main()
