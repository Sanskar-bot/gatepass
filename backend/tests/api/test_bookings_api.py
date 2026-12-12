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
