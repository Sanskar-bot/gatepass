from datetime import timedelta
from decimal import Decimal

import pytest

from app.domain.errors import (
    EventAlreadyStarted,
    EventNotFound,
    InvalidTicketCount,
    NotEnoughSeats,
)
from app.domain.models import Booking, BookingStatus
from tests.unit.conftest import NOW


@pytest.mark.parametrize("tickets", [0, -3])
def test_rejects_zero_or_negative_tickets(service, events, make_event, tickets):
    event = make_event(seats=10)

    with pytest.raises(InvalidTicketCount):
        service.book(user_id=1, event_id=event.id, tickets=tickets)

    assert events.get(event.id).seats_available == 10


@pytest.mark.parametrize("tickets", [2.5, "2", True, None])
def test_rejects_tickets_that_are_not_whole_numbers(service, events, make_event, tickets):
    event = make_event(seats=10)

    with pytest.raises(InvalidTicketCount):
        service.book(user_id=1, event_id=event.id, tickets=tickets)

    assert events.get(event.id).seats_available == 10


def test_rejects_booking_for_unknown_event(service):
    with pytest.raises(EventNotFound):
        service.book(user_id=1, event_id=999, tickets=1)


def test_rejects_more_tickets_than_seats_left(service, events, bookings, make_event):
    event = make_event(seats=3)

    with pytest.raises(NotEnoughSeats):
        service.book(user_id=1, event_id=event.id, tickets=4)

    assert events.get(event.id).seats_available == 3
    assert bookings.all() == []


def test_booking_reduces_seats_left(service, events, make_event):
    event = make_event(seats=10)

    service.book(user_id=1, event_id=event.id, tickets=3)

    assert events.get(event.id).seats_available == 7


def test_booking_is_saved_as_confirmed(service, bookings, make_event):
    event = make_event(seats=10, price="750.00")

    booking = service.book(user_id=42, event_id=event.id, tickets=2)

    expected = Booking(
        id=1,
        user_id=42,
        event_id=event.id,
        tickets=2,
        total_price=Decimal("1500.00"),
        booked_at=NOW,
        status=BookingStatus.CONFIRMED,
    )
    assert booking == expected
    assert bookings.all() == [expected]


@pytest.mark.parametrize(
    "starts_in",
    [timedelta(0), -timedelta(hours=2)],
    ids=["starts-exactly-now", "started-two-hours-ago"],
)
def test_rejects_booking_once_event_has_started(service, events, bookings, make_event, starts_in):
    event = make_event(seats=10, starts_in=starts_in)

    with pytest.raises(EventAlreadyStarted):
        service.book(user_id=1, event_id=event.id, tickets=1)

    assert events.get(event.id).seats_available == 10
    assert bookings.all() == []


def test_booking_exactly_the_remaining_seats_works(service, events, make_event):
    event = make_event(seats=4)

    service.book(user_id=1, event_id=event.id, tickets=4)

    assert events.get(event.id).seats_available == 0


def test_total_keeps_the_price_at_booking_time(service, events, make_event):
    event = make_event(seats=10, price="500.00")
    booking = service.book(user_id=1, event_id=event.id, tickets=2)

    events.get(event.id).ticket_price = Decimal("900.00")

    assert booking.total_price == Decimal("1000.00")
