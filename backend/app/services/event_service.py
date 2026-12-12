from dataclasses import replace

from app.domain.errors import (
    DuplicateEventCode,
    EventHasBookings,
    EventInPast,
    EventNotFound,
    InvalidSeatCount,
    InvalidTicketPrice,
)
from app.domain.models import Event, EventDetails, EventSearch
from app.domain.ports import BookingRepository, Clock, EventRepository
from app.domain.validation import is_whole_number


class EventService:
    def __init__(
        self,
        events: EventRepository,
        bookings: BookingRepository,
        clock: Clock,
    ) -> None:
        self._events = events
        self._bookings = bookings
        self._clock = clock

    def create(self, details: EventDetails, *, seats: int) -> Event:
        """Create an event with the given details and number of seats."""
        if not is_whole_number(seats) or seats < 0:
            raise InvalidSeatCount("Seats must be a whole number, 0 or more.")
        self._check_details(details)
        code = normalise_code(details.code)
        self._check_code_is_free(code)
        event = Event(
            id=None,
            code=code,
            name=details.name,
            venue=details.venue,
            category=details.category,
            starts_at=details.starts_at,
            ticket_price=details.ticket_price,
            seats_available=seats,
        )
        return self._events.add(event)

    def search(self, criteria: EventSearch) -> list[Event]:
        """Find upcoming events that match every given filter."""
        return self._events.search(criteria, self._clock.now())

    def update(self, event_id: int, details: EventDetails) -> Event:
        """Change an event's details. Seats can only move through bookings and add_seats."""
        event = self._get_existing(event_id)
        self._check_details(details)
        code = normalise_code(details.code)
        self._check_code_is_free(code, ignoring=event_id)
        changed = replace(
            event,
            code=code,
            name=details.name,
            venue=details.venue,
            category=details.category,
            starts_at=details.starts_at,
            ticket_price=details.ticket_price,
        )
        return self._events.update(changed)

    def delete(self, event_id: int) -> None:
        """Delete an event that nobody has booked."""
        self._get_existing(event_id)
        # Cancelled bookings count too: they are the users' booking history.
        if self._bookings.exists_for_event(event_id):
            raise EventHasBookings("An event with bookings cannot be deleted.")
        self._events.delete(event_id)

    def add_seats(self, event_id: int, seats: int) -> Event:
        """Add seats to an event and return it with the new total."""
        if not is_whole_number(seats) or seats < 1:
            raise InvalidSeatCount("Seats to add must be a whole number, 1 or more.")
        self._get_existing(event_id)
        self._events.add_seats(event_id, seats)
        return self._events.get(event_id)

    def _get_existing(self, event_id: int) -> Event:
        event = self._events.get(event_id)
        if event is None:
            raise EventNotFound(f"Event {event_id} does not exist.")
        return event

    def _check_details(self, details: EventDetails) -> None:
        if details.starts_at <= self._clock.now():
            raise EventInPast("An event must start in the future.")
        if details.ticket_price < 0:
            raise InvalidTicketPrice("Ticket price cannot be negative.")

    def _check_code_is_free(self, code: str, *, ignoring: int | None = None) -> None:
        holder = self._events.get_by_code(code)
        if holder is not None and holder.id != ignoring:
            raise DuplicateEventCode(f"Event code {code} is already in use.")


def normalise_code(code: str) -> str:
    return code.strip().upper()
