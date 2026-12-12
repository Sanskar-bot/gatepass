from datetime import timedelta
from decimal import Decimal
from unittest.mock import ANY

import pytest

from app.domain.models import Event, EventCategory
from app.repositories.events import SqlEventRepository
from tests.api.conftest import API_NOW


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
