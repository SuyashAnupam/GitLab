import multiprocessing
import os
import tempfile
import unittest

from seatdb import SeatDatabase
from seats import SeatError


def try_to_hold(job):
    """Open the database in a separate process and try to hold seat A1."""
    path, user = job
    db = SeatDatabase(path)
    try:
        db.hold("A1", user)
        return user
    except SeatError:
        return None
    finally:
        db.close()


class SeatDatabaseTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "seats.db")
        self.now = 0
        self.db = self.open(["A1", "A2"])

    def open(self, seats=()):
        db = SeatDatabase(self.path, seats, hold_seconds=60, clock=lambda: self.now)
        self.addCleanup(db.close)
        return db

    def test_other_connections_see_a_hold(self):
        other = self.open()
        self.db.hold("A1", "asha")
        self.assertEqual(other.available(), ["A2"])
        with self.assertRaises(SeatError):
            other.hold("A1", "ravi")

    def test_unknown_seat_is_rejected(self):
        with self.assertRaisesRegex(SeatError, "no such seat"):
            self.db.hold("Z9", "asha")

    def test_expired_hold_can_be_taken_over(self):
        self.db.hold("A1", "asha")
        self.now = 60
        self.assertEqual(self.db.available(), ["A1", "A2"])
        self.db.hold("A1", "ravi")
        with self.assertRaises(SeatError):
            self.db.confirm("A1", "asha")
        self.db.confirm("A1", "ravi")

    def test_booking_never_expires(self):
        self.db.hold("A1", "asha")
        self.db.confirm("A1", "asha")
        self.now = 1000
        self.assertEqual(self.open().available(), ["A2"])
        with self.assertRaises(SeatError):
            self.db.hold("A1", "ravi")

    def test_only_the_holder_can_release(self):
        self.db.hold("A1", "asha")
        with self.assertRaises(SeatError):
            self.db.release("A1", "ravi")
        self.db.release("A1", "asha")
        self.assertEqual(self.db.available(), ["A1", "A2"])

    def test_group_hold_is_undone_if_one_seat_is_taken(self):
        self.db.hold("A2", "ravi")
        with self.assertRaises(SeatError):
            self.db.hold_all(["A1", "A2"], "asha")
        self.assertEqual(self.open().available(), ["A1"])

    def test_group_hold_takes_every_seat(self):
        self.db.hold_all(["A1", "A2"], "asha")
        self.assertEqual(self.open().available(), [])

    def test_bookings_leave_out_holds(self):
        self.db.hold_all(["A1", "A2"], "asha")
        self.db.confirm("A2", "asha")
        self.assertEqual(self.db.bookings("asha"), ["A2"])
        self.assertEqual(self.db.bookings("ravi"), [])

    def test_only_one_process_gets_the_seat(self):
        jobs = [(self.path, f"user{n}") for n in range(12)]
        with multiprocessing.get_context("spawn").Pool(4) as pool:
            results = pool.map(try_to_hold, jobs, chunksize=1)
        self.assertEqual(sum(user is not None for user in results), 1)


if __name__ == "__main__":
    unittest.main()
