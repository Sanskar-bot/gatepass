from unittest.mock import ANY

from sqlalchemy import delete, update

from app.db.tables import UserRow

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
