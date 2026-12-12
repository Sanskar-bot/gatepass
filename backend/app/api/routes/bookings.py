from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_booking_service, get_clock, get_current_user, get_session
from app.api.schemas import BookingIn, BookingOut, MyBookingOut
from app.domain.models import User
from app.domain.ports import Clock
from app.services.booking_service import BookingService

router = APIRouter(tags=["bookings"])

CurrentUser = Annotated[User, Depends(get_current_user)]
Bookings = Annotated[BookingService, Depends(get_booking_service)]
DbSession = Annotated[Session, Depends(get_session)]
Now = Annotated[Clock, Depends(get_clock)]


@router.post("/api/events/{event_id}/book", status_code=201)
def book_tickets(
    event_id: int, body: BookingIn, user: CurrentUser, bookings: Bookings, session: DbSession
) -> BookingOut:
    booking = bookings.book(user_id=user.id, event_id=event_id, tickets=body.tickets)
    session.commit()
    return BookingOut.from_booking(booking)


@router.get("/api/bookings/me")
def my_bookings(user: CurrentUser, bookings: Bookings, clock: Now) -> list[MyBookingOut]:
    now = clock.now()
    return [
        MyBookingOut.from_pair(booking, event, now)
        for booking, event in bookings.list_for_user(user.id)
    ]


@router.post("/api/bookings/{booking_id}/cancel")
def cancel_booking(
    booking_id: int, user: CurrentUser, bookings: Bookings, session: DbSession
) -> BookingOut:
    booking = bookings.cancel(user_id=user.id, booking_id=booking_id)
    session.commit()
    return BookingOut.from_booking(booking)
