"""HTTP API for seat booking, built on seatdb."""

from contextlib import closing

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from seatdb import SeatDatabase
from seats import SeatError, UnknownSeatError

DEFAULT_SEATS = [f"{row}{number}" for row in "ABC" for number in range(1, 6)]


class SeatRequest(BaseModel):
    user: str = Field(min_length=1)


def create_app(path="seats.db", seats=DEFAULT_SEATS, hold_seconds=300):
    """Return an app that serves the seats stored in the given database file."""

    def open_db(new_seats=()):
        # SQLite connections belong to one thread, so each request opens its own.
        return closing(SeatDatabase(path, new_seats, hold_seconds))

    with open_db(seats):
        pass  # creates the tables and seats before the first request

    app = FastAPI(title="Seat booking")

    @app.exception_handler(SeatError)
    def seat_error(request, error):
        status = 404 if isinstance(error, UnknownSeatError) else 409
        return JSONResponse({"detail": str(error)}, status_code=status)

    @app.get("/seats")
    def list_available():
        with open_db() as db:
            return {"available": db.available()}

    @app.post("/seats/{seat}/hold", status_code=201)
    def hold(seat: str, request: SeatRequest):
        with open_db() as db:
            db.hold(seat, request.user)
        return {"seat": seat, "user": request.user, "status": "held"}

    @app.post("/seats/{seat}/confirm")
    def confirm(seat: str, request: SeatRequest):
        with open_db() as db:
            db.confirm(seat, request.user)
        return {"seat": seat, "user": request.user, "status": "booked"}

    @app.post("/seats/{seat}/release")
    def release(seat: str, request: SeatRequest):
        with open_db() as db:
            db.release(seat, request.user)
        return {"seat": seat, "status": "free"}

    return app
