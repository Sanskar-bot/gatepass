import pytest

from app.domain.errors import BookingNotFound, NotBookingOwner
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
