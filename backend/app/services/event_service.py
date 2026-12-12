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
        return None
