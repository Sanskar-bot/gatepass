from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_booking_service, get_current_user, get_session
from app.api.schemas import BookingIn, BookingOut
from app.domain.models import User
from app.services.booking_service import BookingService

router = APIRouter(tags=["bookings"])

CurrentUser = Annotated[User, Depends(get_current_user)]
Bookings = Annotated[BookingService, Depends(get_booking_service)]
DbSession = Annotated[Session, Depends(get_session)]


@router.post("/api/events/{event_id}/book", status_code=201)
def book_tickets(
    event_id: int, body: BookingIn, user: CurrentUser, bookings: Bookings, session: DbSession
) -> BookingOut:
    booking = bookings.book(user_id=user.id, event_id=event_id, tickets=body.tickets)
    session.commit()
    return BookingOut.from_booking(booking)
