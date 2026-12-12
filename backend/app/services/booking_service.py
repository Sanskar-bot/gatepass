from app.domain.errors import (
    BookingAlreadyCancelled,
    BookingNotFound,
    EventAlreadyStarted,
    EventNotFound,
    InvalidTicketCount,
    NotBookingOwner,
    NotEnoughSeats,
)
from app.domain.models import Booking, BookingStatus, Event
from app.domain.ports import BookingRepository, Clock, EventRepository
from app.domain.validation import is_whole_number


class BookingService:
    def __init__(
        self,
        events: EventRepository,
        bookings: BookingRepository,
        clock: Clock,
    ) -> None:
        self._events = events
        self._bookings = bookings
        self._clock = clock

    def book(self, *, user_id: int, event_id: int, tickets: int) -> Booking:
        """Book tickets for an event and return the confirmed booking."""
        _check_ticket_count(tickets)
        event = self._events.get(event_id)
        if event is None:
            raise EventNotFound(f"Event {event_id} does not exist.")
        now = self._clock.now()
        if event.has_started(now):
            raise EventAlreadyStarted("This event has already started.")
        if not self._events.try_reserve_seats(event_id, tickets):
            raise NotEnoughSeats(f"Not enough seats left for {tickets} tickets.")
        booking = Booking(
            id=None,
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=event.ticket_price * tickets,
            booked_at=now,
            status=BookingStatus.CONFIRMED,
        )
        return self._bookings.add(booking)

    def list_for_user(self, user_id: int) -> list[tuple[Booking, Event]]:
        """Return the user's bookings with their events, newest first."""
        return self._bookings.list_for_user(user_id)

    def cancel(self, *, user_id: int, booking_id: int) -> Booking:
        """Cancel the user's booking and give its seats back to the event."""
        booking = self._bookings.get(booking_id)
        if booking is None:
            raise BookingNotFound(f"Booking {booking_id} does not exist.")
        if booking.user_id != user_id:
            raise NotBookingOwner("Only the person who made a booking can cancel it.")
        event = self._events.get(booking.event_id)
        if event.has_started(self._clock.now()):
            raise EventAlreadyStarted("This event has already started.")
        # The repository flips confirmed -> cancelled atomically, so two racing
        # cancels cannot both return the seats.
        if not self._bookings.try_mark_cancelled(booking_id):
            raise BookingAlreadyCancelled("This booking is already cancelled.")
        self._events.add_seats(booking.event_id, booking.tickets)
        return self._bookings.get(booking_id)


def _check_ticket_count(tickets: object) -> None:
    if not is_whole_number(tickets):
        raise InvalidTicketCount("Tickets must be a whole number.")
    if tickets < 1:
        raise InvalidTicketCount("Tickets must be at least 1.")
