from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.errors import DuplicateEventCode
from app.domain.models import Event, EventCategory
from app.repositories.events import SqlEventRepository

STARTS_AT = datetime(2027, 1, 18, 14, 30, tzinfo=UTC)


def new_event(**changes) -> Event:
    fields = {
        "id": None,
        "code": "MUM-INDIE-0118",
        "name": "Indie Night at the Bandra Basement",
        "venue": "The Bandra Basement, Mumbai",
        "category": EventCategory.CONCERT,
        "starts_at": STARTS_AT,
        "ticket_price": Decimal("799.00"),
        "seats_available": 120,
    }
    return Event(**(fields | changes))


@pytest.fixture
def events(session) -> SqlEventRepository:
    return SqlEventRepository(session)


def test_add_then_get_returns_the_same_event(events):
    saved = events.add(new_event())

    loaded = events.get(saved.id)

    assert loaded == new_event(id=saved.id)
    assert loaded.starts_at.utcoffset() is not None


def test_get_by_code_finds_the_event(events):
    saved = events.add(new_event(code="MUM-INDIE-0118"))
    events.add(new_event(code="PUN-JAZZ-0207"))

    assert events.get_by_code("MUM-INDIE-0118") == saved
    assert events.get_by_code("NOPE-0000") is None


def test_add_turns_a_duplicate_code_into_a_domain_error(events):
    first = events.add(new_event(code="MUM-INDIE-0118"))

    with pytest.raises(DuplicateEventCode):
        events.add(new_event(code="MUM-INDIE-0118", name="Copy"))

    # The failed insert must not poison the rest of the transaction.
    assert events.get_by_code("MUM-INDIE-0118") == first


def test_update_saves_the_new_details(events):
    saved = events.add(new_event())
    changed = new_event(
        id=saved.id,
        code="MUM-INDIE-0119",
        name="Indie Night, encore",
        starts_at=STARTS_AT + timedelta(days=1),
        ticket_price=Decimal("899.50"),
    )

    events.update(changed)

    assert events.get(saved.id) == changed


def test_update_turns_a_duplicate_code_into_a_domain_error(events):
    events.add(new_event(code="MUM-INDIE-0118"))
    other = events.add(new_event(code="PUN-JAZZ-0207"))

    with pytest.raises(DuplicateEventCode):
        events.update(new_event(id=other.id, code="MUM-INDIE-0118"))

    assert events.get(other.id).code == "PUN-JAZZ-0207"


def test_delete_removes_the_event(events):
    saved = events.add(new_event())

    events.delete(saved.id)

    assert events.get(saved.id) is None


def test_add_seats_increases_the_stored_count(events):
    saved = events.add(new_event(seats_available=120))

    events.add_seats(saved.id, 30)

    assert events.get(saved.id).seats_available == 150


def test_try_reserve_seats_takes_seats_when_enough_are_left(events):
    saved = events.add(new_event(seats_available=5))

    assert events.try_reserve_seats(saved.id, 5) is True
    assert events.get(saved.id).seats_available == 0


def test_try_reserve_seats_refuses_when_too_few_are_left(events):
    saved = events.add(new_event(seats_available=5))

    assert events.try_reserve_seats(saved.id, 6) is False
    assert events.get(saved.id).seats_available == 5


def test_other_integrity_errors_are_not_mistaken_for_a_duplicate_code(events):
    with pytest.raises(IntegrityError, match="ck_events_seats_not_negative"):
        events.add(new_event(seats_available=-1))
