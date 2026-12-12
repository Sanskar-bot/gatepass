from datetime import timedelta

import pytest

from app.domain.errors import (
    BookingAlreadyCancelled,
    BookingNotFound,
    EventAlreadyStarted,
    NotBookingOwner,
)
from app.domain.models import BookingStatus


def test_rejects_cancelling_an_unknown_booking(service):
    with pytest.raises(BookingNotFound):
        service.cancel(user_id=1, booking_id=999)


def test_rejects_cancelling_someone_elses_booking(service, bookings, make_event):
    event = make_event(seats=10)
    booking = service.book(user_id=1, event_id=event.id, tickets=2)

    with pytest.raises(NotBookingOwner):
        service.cancel(user_id=2, booking_id=booking.id)

    assert bookings.get(booking.id).status == BookingStatus.CONFIRMED


def test_cancelling_marks_booking_cancelled_and_returns_seats(
    service, events, bookings, make_event
):
    event = make_event(seats=10)
    booking = service.book(user_id=1, event_id=event.id, tickets=3)

    cancelled = service.cancel(user_id=1, booking_id=booking.id)

    assert cancelled.status == BookingStatus.CANCELLED
    assert bookings.get(booking.id).status == BookingStatus.CANCELLED
    assert events.get(event.id).seats_available == 10


def test_rejects_cancelling_twice_without_returning_seats_twice(service, events, make_event):
    event = make_event(seats=10)
    booking = service.book(user_id=1, event_id=event.id, tickets=3)
    service.cancel(user_id=1, booking_id=booking.id)

    with pytest.raises(BookingAlreadyCancelled):
        service.cancel(user_id=1, booking_id=booking.id)

    assert events.get(event.id).seats_available == 10


@pytest.mark.parametrize(
    "time_passed",
    [timedelta(days=2), timedelta(days=3)],
    ids=["at-the-start-time", "a-day-after-the-start"],
)
def test_rejects_cancelling_once_the_event_has_started(
    service, events, bookings, clock, make_event, time_passed
):
    event = make_event(seats=10, starts_in=timedelta(days=2))
    booking = service.book(user_id=1, event_id=event.id, tickets=3)
    clock.advance(time_passed)

    with pytest.raises(EventAlreadyStarted):
        service.cancel(user_id=1, booking_id=booking.id)

    assert bookings.get(booking.id).status == BookingStatus.CONFIRMED
    assert events.get(event.id).seats_available == 7
