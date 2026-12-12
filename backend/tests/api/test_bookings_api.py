from datetime import timedelta
from decimal import Decimal
from unittest.mock import ANY

import pytest

from app.domain.models import Event, EventCategory
from app.repositories.bookings import SqlBookingRepository
from app.repositories.events import SqlEventRepository
from tests.api.conftest import API_NOW, PASSWORD


@pytest.fixture
def make_event(session):
    def _make_event(code="PUN-JAZZ-0207", seats=10, price="650.00", starts_in=timedelta(days=5)):
        return SqlEventRepository(session).add(
            Event(
                id=None,
                code=code,
                name="Jazz Evening at the Courtyard",
                venue="The Courtyard, Koregaon Park, Pune",
                category=EventCategory.CONCERT,
                starts_at=API_NOW + starts_in,
                ticket_price=Decimal(price),
                seats_available=seats,
            )
        )

    return _make_event


def test_booking_tickets_returns_a_confirmed_booking(client, make_event, user_headers):
    event = make_event(seats=10, price="650.00")

    response = client.post(
        f"/api/events/{event.id}/book", json={"tickets": 2}, headers=user_headers
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": ANY,
        "event_id": event.id,
        "tickets": 2,
        "total_price": "1300.00",
        "booked_at": API_NOW.isoformat(),
        "status": "confirmed",
    }


@pytest.mark.parametrize(
    ("event_kwargs", "body", "status", "code"),
    [
        ({}, {"tickets": True}, 422, "validation_error"),
        ({}, {"tickets": "2"}, 422, "validation_error"),
        ({}, {"tickets": 0}, 400, "invalid_ticket_count"),
        ({"seats": 3}, {"tickets": 4}, 409, "not_enough_seats"),
        ({"starts_in": timedelta(0)}, {"tickets": 1}, 409, "event_already_started"),
    ],
    ids=["bool", "string", "zero", "too-many", "started"],
)
def test_booking_failures(client, make_event, user_headers, event_kwargs, body, status, code):
    event = make_event(**event_kwargs)

    response = client.post(f"/api/events/{event.id}/book", json=body, headers=user_headers)

    assert response.status_code == status
    assert response.json()["error"]["code"] == code


def test_booking_an_unknown_event_is_404(client, user_headers):
    response = client.post("/api/events/999999/book", json={"tickets": 1}, headers=user_headers)

    assert response.status_code == 404


def test_booking_needs_a_token(client, make_event):
    event = make_event()

    response = client.post(f"/api/events/{event.id}/book", json={"tickets": 1})

    assert response.status_code == 401


def test_my_bookings_are_newest_first_with_event_details_and_can_cancel(
    client, session, clock, make_event, login_as
):
    asha = login_as("asha@example.com")
    ravi = login_as("ravi@example.com")
    soon = make_event(code="SOON", starts_in=timedelta(days=1))
    later = make_event(code="LATER", starts_in=timedelta(days=9))
    book = client.post

    started_booking = book(f"/api/events/{soon.id}/book", json={"tickets": 1}, headers=asha).json()
    clock.advance(timedelta(minutes=1))
    cancelled = book(f"/api/events/{later.id}/book", json={"tickets": 2}, headers=asha).json()
    SqlBookingRepository(session).try_mark_cancelled(cancelled["id"])
    clock.advance(timedelta(minutes=1))
    open_booking = book(f"/api/events/{later.id}/book", json={"tickets": 3}, headers=asha).json()
    book(f"/api/events/{later.id}/book", json={"tickets": 1}, headers=ravi)
    clock.advance(timedelta(days=2))  # SOON has now started, and the old token has expired
    token = client.post(
        "/api/auth/login", json={"email": "asha@example.com", "password": PASSWORD}
    ).json()["access_token"]

    response = client.get("/api/bookings/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    rows = response.json()
    assert [row["id"] for row in rows] == [
        open_booking["id"],
        cancelled["id"],
        started_booking["id"],
    ]
    assert [row["can_cancel"] for row in rows] == [True, False, False]
    assert rows[0]["event"]["code"] == "LATER"
    assert rows[0]["total_price"] == "1950.00"


def test_cancelling_my_booking_returns_the_seats(client, session, make_event, user_headers):
    event = make_event(seats=10)
    booking = client.post(
        f"/api/events/{event.id}/book", json={"tickets": 4}, headers=user_headers
    ).json()

    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert SqlEventRepository(session).get(event.id).seats_available == 10


def test_cancel_failures(client, make_event, login_as):
    asha, ravi = login_as("asha@example.com"), login_as("ravi@example.com")
    event = make_event()
    booking = client.post(f"/api/events/{event.id}/book", json={"tickets": 1}, headers=asha).json()
    cancel_url = f"/api/bookings/{booking['id']}/cancel"

    assert client.post(cancel_url, headers=ravi).status_code == 403
    assert client.post("/api/bookings/999999/cancel", headers=asha).status_code == 404
    assert client.post(cancel_url, headers=asha).status_code == 200
    second = client.post(cancel_url, headers=asha)
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "booking_already_cancelled"
