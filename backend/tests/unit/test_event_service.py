from dataclasses import replace
from datetime import timedelta
from decimal import Decimal

import pytest

from app.domain.errors import (
    DuplicateEventCode,
    EventHasBookings,
    EventInPast,
    EventNotFound,
    InvalidSeatCount,
    InvalidTicketPrice,
)
from app.domain.models import Event, EventCategory, EventDetails
from tests.unit.fakes import NOW

DETAILS = EventDetails(
    code="BLR-DEVCONF-0214",
    name="Bengaluru Dev Conference",
    venue="NIMHANS Convention Centre",
    category=EventCategory.CONFERENCE,
    starts_at=NOW + timedelta(days=30),
    ticket_price=Decimal("1500.00"),
)


def details(**changes) -> EventDetails:
    return replace(DETAILS, **changes)


def test_create_saves_the_event(event_service, events):
    event = event_service.create(details(), seats=200)

    expected = Event(
        id=1,
        code="BLR-DEVCONF-0214",
        name="Bengaluru Dev Conference",
        venue="NIMHANS Convention Centre",
        category=EventCategory.CONFERENCE,
        starts_at=NOW + timedelta(days=30),
        ticket_price=Decimal("1500.00"),
        seats_available=200,
    )
    assert event == expected
    assert events.all() == [expected]


def test_create_rejects_a_code_that_is_already_used(event_service, events):
    event_service.create(details(), seats=200)

    with pytest.raises(DuplicateEventCode):
        event_service.create(details(name="Another Conference"), seats=50)

    assert len(events.all()) == 1


def test_create_stores_the_code_trimmed_and_upper_cased(event_service):
    event = event_service.create(details(code="  mum-indie-0118 "), seats=80)

    assert event.code == "MUM-INDIE-0118"


def test_create_compares_codes_ignoring_case_and_spaces(event_service):
    event_service.create(details(code="BLR-DEVCONF-0214"), seats=200)

    with pytest.raises(DuplicateEventCode):
        event_service.create(details(code=" blr-devconf-0214"), seats=50)


@pytest.mark.parametrize(
    "starts_at", [NOW, NOW - timedelta(days=1)], ids=["starting-now", "yesterday"]
)
def test_create_rejects_an_event_that_is_not_in_the_future(event_service, events, starts_at):
    with pytest.raises(EventInPast):
        event_service.create(details(starts_at=starts_at), seats=100)

    assert events.all() == []


def test_create_rejects_a_negative_price(event_service, events):
    with pytest.raises(InvalidTicketPrice):
        event_service.create(details(ticket_price=Decimal("-0.01")), seats=100)

    assert events.all() == []


def test_create_allows_a_free_event(event_service):
    event = event_service.create(details(ticket_price=Decimal("0.00")), seats=100)

    assert event.ticket_price == Decimal("0.00")


@pytest.mark.parametrize("seats", [-1, 2.5, True, None, "10"])
def test_create_rejects_seats_that_are_not_a_whole_number_from_zero(event_service, events, seats):
    with pytest.raises(InvalidSeatCount):
        event_service.create(details(), seats=seats)

    assert events.all() == []


def test_create_allows_zero_seats(event_service):
    event = event_service.create(details(), seats=0)

    assert event.seats_available == 0


def test_update_rejects_an_unknown_event(event_service):
    with pytest.raises(EventNotFound):
        event_service.update(999, details())


def test_update_changes_details_but_keeps_seats(event_service, events):
    created = event_service.create(details(), seats=200)
    new_details = details(
        code="BLR-DEVCONF-0215",
        name="Bengaluru Dev Conference, day two",
        venue="Bangalore International Exhibition Centre",
        starts_at=NOW + timedelta(days=31),
        ticket_price=Decimal("1800.00"),
    )

    updated = event_service.update(created.id, new_details)

    expected = Event(
        id=created.id,
        code="BLR-DEVCONF-0215",
        name="Bengaluru Dev Conference, day two",
        venue="Bangalore International Exhibition Centre",
        category=EventCategory.CONFERENCE,
        starts_at=NOW + timedelta(days=31),
        ticket_price=Decimal("1800.00"),
        seats_available=200,
    )
    assert updated == expected
    assert events.get(created.id) == expected


def test_update_rejects_a_code_used_by_another_event(event_service, events):
    event_service.create(details(code="BLR-DEVCONF-0214"), seats=200)
    other = event_service.create(details(code="MUM-INDIE-0118"), seats=80)

    with pytest.raises(DuplicateEventCode):
        event_service.update(other.id, details(code="blr-devconf-0214"))

    assert events.get(other.id).code == "MUM-INDIE-0118"


def test_update_allows_keeping_the_events_own_code(event_service):
    created = event_service.create(details(code="BLR-DEVCONF-0214"), seats=200)

    updated = event_service.update(created.id, details(code="BLR-DEVCONF-0214", name="Renamed"))

    assert updated.name == "Renamed"


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"starts_at": NOW}, EventInPast),
        ({"ticket_price": Decimal("-1.00")}, InvalidTicketPrice),
    ],
    ids=["moved-into-the-past", "negative-price"],
)
def test_update_applies_the_same_rules_as_create(event_service, events, changes, error):
    created = event_service.create(details(), seats=200)

    with pytest.raises(error):
        event_service.update(created.id, details(**changes))

    assert events.get(created.id) == created


def test_delete_removes_an_event(event_service, events):
    created = event_service.create(details(), seats=200)

    event_service.delete(created.id)

    assert events.get(created.id) is None


def test_delete_rejects_an_unknown_event(event_service):
    with pytest.raises(EventNotFound):
        event_service.delete(999)


@pytest.mark.parametrize("then_cancel", [False, True], ids=["confirmed", "cancelled"])
def test_delete_rejects_an_event_that_has_bookings(
    event_service, service, events, then_cancel
):
    created = event_service.create(details(), seats=200)
    booking = service.book(user_id=1, event_id=created.id, tickets=2)
    if then_cancel:
        service.cancel(user_id=1, booking_id=booking.id)

    with pytest.raises(EventHasBookings):
        event_service.delete(created.id)

    assert events.get(created.id) is not None


def test_add_seats_increases_seats_available(event_service, events):
    created = event_service.create(details(), seats=200)

    event_service.add_seats(created.id, 50)

    assert events.get(created.id).seats_available == 250


def test_add_seats_rejects_an_unknown_event(event_service):
    with pytest.raises(EventNotFound):
        event_service.add_seats(999, 50)


@pytest.mark.parametrize("seats", [0, -5, 2.5, True])
def test_add_seats_needs_a_whole_number_of_at_least_one(event_service, events, seats):
    created = event_service.create(details(), seats=200)

    with pytest.raises(InvalidSeatCount):
        event_service.add_seats(created.id, seats)

    assert events.get(created.id).seats_available == 200
