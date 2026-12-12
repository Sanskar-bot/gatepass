import pytest

from app.domain.errors import EventNotFound, InvalidTicketCount, NotEnoughSeats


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
