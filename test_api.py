import os
import tempfile
import unittest

try:
    from fastapi.testclient import TestClient

    from api import create_app
except ImportError as error:
    raise unittest.SkipTest("run: pip install -r requirements.txt") from error


class ApiTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = os.path.join(folder.name, "seats.db")
        self.client = TestClient(create_app(path, ["A1", "A2", "A3"]))
        self.addCleanup(self.client.close)

    def post(self, path, **body):
        return self.client.post(path, json=body)

    def available(self):
        return self.client.get("/seats").json()["available"]

    def test_hold_then_confirm(self):
        self.assertEqual(self.post("/seats/A1/hold", user="asha").status_code, 201)
        self.assertEqual(self.post("/seats/A1/confirm", user="asha").status_code, 200)
        self.assertEqual(self.available(), ["A2", "A3"])
        self.assertEqual(self.client.get("/users/asha/bookings").json(),
                         {"user": "asha", "seats": ["A1"]})

    def test_taken_seat_is_a_conflict(self):
        self.post("/seats/A1/hold", user="asha")
        response = self.post("/seats/A1/hold", user="ravi")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"detail": "seat A1 is taken"})

    def test_unknown_seat_is_not_found(self):
        self.assertEqual(self.post("/seats/Z9/hold", user="asha").status_code, 404)

    def test_user_is_required(self):
        self.assertEqual(self.post("/seats/A1/hold").status_code, 422)
        self.assertEqual(self.post("/seats/A1/hold", user="").status_code, 422)

    def test_release_frees_the_seat(self):
        self.post("/seats/A1/hold", user="asha")
        self.assertEqual(self.post("/seats/A1/release", user="ravi").status_code, 409)
        self.assertEqual(self.post("/seats/A1/release", user="asha").status_code, 200)
        self.assertEqual(self.available(), ["A1", "A2", "A3"])

    def test_group_hold_is_all_or_nothing(self):
        self.post("/seats/A2/hold", user="ravi")
        response = self.post("/holds", user="asha", seats=["A1", "A2"])
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.available(), ["A1", "A3"])
        response = self.post("/holds", user="asha", seats=["A1", "A3"])
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.available(), [])


if __name__ == "__main__":
    unittest.main()
