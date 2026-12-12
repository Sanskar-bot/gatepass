from dataclasses import replace

from app.domain.errors import (
    DuplicateEventCode,
    EventInPast,
    EventNotFound,
    InvalidSeatCount,
    InvalidTicketPrice,
)
from app.domain.models import Event, EventDetails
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
        if details.starts_at <= self._clock.now():
            raise EventInPast("An event must start in the future.")
        if details.ticket_price < 0:
            raise InvalidTicketPrice("Ticket price cannot be negative.")
        code = normalise_code(details.code)
        if self._events.get_by_code(code) is not None:
            raise DuplicateEventCode(f"Event code {code} is already in use.")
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

    def update(self, event_id: int, details: EventDetails) -> Event:
        """Change an event's details. Seats can only move through bookings and add_seats."""
        event = self._events.get(event_id)
        if event is None:
            raise EventNotFound(f"Event {event_id} does not exist.")
        if details.starts_at <= self._clock.now():
            raise EventInPast("An event must start in the future.")
        if details.ticket_price < 0:
            raise InvalidTicketPrice("Ticket price cannot be negative.")
        code = normalise_code(details.code)
        holder = self._events.get_by_code(code)
        if holder is not None and holder.id != event_id:
            raise DuplicateEventCode(f"Event code {code} is already in use.")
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


def normalise_code(code: str) -> str:
    return code.strip().upper()
