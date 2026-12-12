from app.domain.models import Event, EventDetails
from app.domain.ports import BookingRepository, Clock, EventRepository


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
        event = Event(
            id=None,
            code=details.code,
            name=details.name,
            venue=details.venue,
            category=details.category,
            starts_at=details.starts_at,
            ticket_price=details.ticket_price,
            seats_available=seats,
        )
        return self._events.add(event)
