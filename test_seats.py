import threading
import time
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


class ExpiryTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.seats = SeatMap(["A1"], hold_seconds=60, clock=lambda: self.now)
        self.seats.hold("A1", "asha")

    def test_hold_lasts_until_the_limit(self):
        self.now = 59
        self.assertEqual(self.seats.available(), [])
        self.now = 60
        self.assertEqual(self.seats.available(), ["A1"])

    def test_expired_hold_cannot_be_confirmed(self):
        self.now = 60
        with self.assertRaises(SeatError):
            self.seats.confirm("A1", "asha")

    def test_booking_does_not_expire(self):
        self.seats.confirm("A1", "asha")
        self.now = 1000
        self.assertEqual(self.seats.available(), [])


class ConcurrencyTests(unittest.TestCase):
    def test_only_one_of_many_users_gets_the_seat(self):
        def slow_clock():
            time.sleep(0.001)  # gives other threads a chance to interfere
            return 0

        seats = SeatMap(["A1"], clock=slow_clock)
        start = threading.Barrier(10)
        winners = []

        def try_to_hold(user):
            start.wait()
            try:
                seats.hold("A1", user)
                winners.append(user)
            except SeatError:
                pass

        threads = [threading.Thread(target=try_to_hold, args=(n,)) for n in range(10)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(len(winners), 1)


if __name__ == "__main__":
    unittest.main()
