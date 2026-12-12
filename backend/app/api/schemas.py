from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, Field, StrictInt, field_serializer

from app.domain.models import (
    Booking,
    BookingStatus,
    Event,
    EventCategory,
    EventDetails,
    Role,
    User,
)


class Credentials(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    role: Role

    @classmethod
    def from_user(cls, user: User) -> "UserOut":
        return cls(id=user.id, email=user.email, role=user.role)


class LoginOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class EventIn(BaseModel):
    code: Annotated[str, Field(min_length=1, max_length=40)]
    name: Annotated[str, Field(min_length=1, max_length=200)]
    venue: Annotated[str, Field(min_length=1, max_length=200)]
    category: EventCategory
    # Naive times are refused: "19:00" means nothing without a zone.
    starts_at: AwareDatetime
    ticket_price: Annotated[Decimal, Field(max_digits=10, decimal_places=2)]

    def to_details(self) -> EventDetails:
        return EventDetails(
            code=self.code,
            name=self.name,
            venue=self.venue,
            category=self.category,
            starts_at=self.starts_at,
            ticket_price=self.ticket_price,
        )


class NewEventIn(EventIn):
    seats: StrictInt


class EventOut(BaseModel):
    id: int
    code: str
    name: str
    venue: str
    category: EventCategory
    starts_at: datetime
    ticket_price: Decimal
    seats_available: int
    is_sold_out: bool
    has_started: bool

    @field_serializer("starts_at")
    def _in_utc(self, value: datetime) -> str:
        # Postgres returns times in the server's zone; always answer in UTC.
        return value.astimezone(UTC).isoformat()

    @classmethod
    def from_event(cls, event: Event, now: datetime) -> "EventOut":
        return cls(
            id=event.id,
            code=event.code,
            name=event.name,
            venue=event.venue,
            category=event.category,
            starts_at=event.starts_at,
            ticket_price=event.ticket_price,
            seats_available=event.seats_available,
            is_sold_out=event.seats_available == 0,
            has_started=event.has_started(now),
        )


class BookingIn(BaseModel):
    # StrictInt: JSON true or "2" must not slip through as a ticket count.
    tickets: StrictInt


class BookingOut(BaseModel):
    id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: BookingStatus

    @field_serializer("booked_at")
    def _in_utc(self, value: datetime) -> str:
        return value.astimezone(UTC).isoformat()

    @classmethod
    def from_booking(cls, booking: Booking) -> "BookingOut":
        return cls(
            id=booking.id,
            event_id=booking.event_id,
            tickets=booking.tickets,
            total_price=booking.total_price,
            booked_at=booking.booked_at,
            status=booking.status,
        )


class AddSeatsIn(BaseModel):
    seats: StrictInt


class MyBookingOut(BookingOut):
    event: EventOut
    can_cancel: bool

    @classmethod
    def from_pair(cls, booking: Booking, event: Event, now: datetime) -> "MyBookingOut":
        return cls(
            **BookingOut.from_booking(booking).model_dump(),
            event=EventOut.from_event(event, now),
            can_cancel=booking.can_be_cancelled(event, now),
        )
