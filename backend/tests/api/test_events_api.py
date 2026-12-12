from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import ANY

import pytest
from sqlalchemy import delete, update

from app.db.tables import UserRow
from app.domain.models import Booking, BookingStatus, Event, EventCategory
from app.repositories.bookings import SqlBookingRepository
from app.repositories.events import SqlEventRepository
from app.repositories.users import SqlUserRepository
from tests.api.conftest import API_NOW

EVENT = {
    "code": "BLR-DEVCONF-0214",
    "name": "Bengaluru Dev Conference",
    "venue": "NIMHANS Convention Centre",
    "category": "conference",
    "starts_at": "2027-02-14T09:30:00+05:30",
    "ticket_price": "1500.00",
    "seats": 200,
}


def test_creating_an_event_without_a_token_is_401(client):
    response = client.post("/api/events", json=EVENT)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


def test_creating_an_event_as_a_regular_user_is_403(client, user_headers):
    response = client.post("/api/events", json=EVENT, headers=user_headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "admin_only"


def test_an_admin_creates_an_event(client, admin_headers):
    response = client.post("/api/events", json=EVENT, headers=admin_headers)

    assert response.status_code == 201
    assert response.json() == {
        "id": ANY,
        "code": "BLR-DEVCONF-0214",
        "name": "Bengaluru Dev Conference",
        "venue": "NIMHANS Convention Centre",
        "category": "conference",
        "starts_at": "2027-02-14T04:00:00+00:00",
        "ticket_price": "1500.00",
        "seats_available": 200,
        "is_sold_out": False,
        "has_started": False,
    }


def test_creating_an_event_with_a_used_code_is_409(client, admin_headers):
    client.post("/api/events", json=EVENT, headers=admin_headers)

    response = client.post(
        "/api/events", json=EVENT | {"code": "blr-devconf-0214 "}, headers=admin_headers
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "duplicate_event_code"


def test_a_demoted_admin_loses_access_at_once(client, session, admin_headers):
    session.execute(
        update(UserRow).where(UserRow.email == "admin@gatepass.dev").values(role="user")
    )

    response = client.post("/api/events", json=EVENT, headers=admin_headers)

    assert response.status_code == 403


def test_a_token_for_a_deleted_user_is_401(client, session, user_headers):
    session.execute(delete(UserRow).where(UserRow.email == "asha@example.com"))

    # A live regular user would get 403 here; 401 shows the account was looked up.
    response = client.post("/api/events", json=EVENT, headers=user_headers)

    assert response.status_code == 401


def add_event(session, code: str, starts_at: datetime, **changes) -> Event:
    fields = {
        "id": None,
        "code": code,
        "name": f"Event {code}",
        "venue": "Somewhere",
        "category": EventCategory.CONCERT,
        "starts_at": starts_at,
        "ticket_price": Decimal("500.00"),
        "seats_available": 50,
    }
    return SqlEventRepository(session).add(Event(**(fields | changes)))


def test_listing_events_shows_upcoming_ones_soonest_first(client, session, user_headers):
    add_event(session, "LATER", API_NOW + timedelta(days=9))
    add_event(session, "PAST", API_NOW - timedelta(days=1))
    add_event(session, "SOON", API_NOW + timedelta(hours=2))

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["SOON", "LATER"]


def test_listing_events_needs_a_token(client):
    assert client.get("/api/events").status_code == 401


def test_search_combines_the_filters(client, session, user_headers):
    add_event(
        session,
        "HIT",
        API_NOW + timedelta(days=3),
        name="Jazz by the Lake",
        ticket_price=Decimal("800.00"),
    )
    add_event(
        session,
        "TOO-CHEAP",
        API_NOW + timedelta(days=4),
        name="Jazz Jam",
        ticket_price=Decimal("200.00"),
    )
    add_event(
        session,
        "WRONG-KIND",
        API_NOW + timedelta(days=5),
        name="Jazz History",
        category=EventCategory.CONFERENCE,
        ticket_price=Decimal("900.00"),
    )

    response = client.get(
        "/api/events/search",
        params={
            "name": "jazz",
            "category": "concert",
            "min_price": "500",
            "max_price": "1000",
            "starts_from": (API_NOW + timedelta(days=1)).isoformat(),
        },
        headers=user_headers,
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["HIT"]


def test_search_with_a_back_to_front_price_range_is_400(client, user_headers):
    response = client.get(
        "/api/events/search", params={"min_price": "900", "max_price": "100"}, headers=user_headers
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_search_range"


def test_an_admin_updates_an_event_but_not_its_seats(client, admin_headers):
    created = client.post("/api/events", json=EVENT, headers=admin_headers).json()
    changes = EVENT | {"name": "Dev Conference 2027", "ticket_price": "1750.50", "seats": 5}

    response = client.put(f"/api/events/{created['id']}", json=changes, headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Dev Conference 2027"
    assert body["ticket_price"] == "1750.50"
    assert body["seats_available"] == 200


def test_updating_an_unknown_event_is_404(client, admin_headers):
    response = client.put("/api/events/999999", json=EVENT, headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "event_not_found"


def test_an_admin_deletes_an_event_nobody_booked(client, admin_headers, user_headers):
    created = client.post("/api/events", json=EVENT, headers=admin_headers).json()

    response = client.delete(f"/api/events/{created['id']}", headers=admin_headers)

    assert response.status_code == 204
    assert client.get("/api/events", headers=user_headers).json() == []


def test_deleting_an_event_with_bookings_is_409(client, session, admin_headers):
    event = add_event(session, "BOOKED", API_NOW + timedelta(days=3))
    admin = SqlUserRepository(session).get_by_email("admin@gatepass.dev")
    SqlBookingRepository(session).add(
        Booking(
            id=None,
            user_id=admin.id,
            event_id=event.id,
            tickets=1,
            total_price=Decimal("500.00"),
            booked_at=API_NOW,
            status=BookingStatus.CONFIRMED,
        )
    )

    response = client.delete(f"/api/events/{event.id}", headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "event_has_bookings"


def test_an_event_with_no_seats_left_is_marked_sold_out(client, session, user_headers):
    add_event(session, "FULL", API_NOW + timedelta(days=2), seats_available=0)

    [event] = client.get("/api/events", headers=user_headers).json()

    assert event["is_sold_out"] is True


def test_an_admin_adds_seats(client, session, admin_headers):
    event = add_event(session, "GROW", API_NOW + timedelta(days=3), seats_available=10)

    response = client.post(
        f"/api/events/{event.id}/add-seats", json={"seats": 50}, headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 60


@pytest.mark.parametrize(
    ("body", "status"), [({"seats": 0}, 400), ({"seats": True}, 422)], ids=["zero", "bool"]
)
def test_adding_an_invalid_number_of_seats_is_rejected(
    client, session, admin_headers, body, status
):
    event = add_event(session, "GROW", API_NOW + timedelta(days=3), seats_available=10)

    response = client.post(f"/api/events/{event.id}/add-seats", json=body, headers=admin_headers)

    assert response.status_code == status


def test_adding_seats_as_a_regular_user_is_403(client, session, user_headers):
    event = add_event(session, "GROW", API_NOW + timedelta(days=3))

    response = client.post(
        f"/api/events/{event.id}/add-seats", json={"seats": 5}, headers=user_headers
    )

    assert response.status_code == 403
