from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_clock,
    get_current_user,
    get_event_service,
    get_session,
    require_admin,
)
from app.api.schemas import EventOut, NewEventIn
from app.domain.models import EventSearch, User
from app.domain.ports import Clock
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])

AdminUser = Annotated[User, Depends(require_admin)]
CurrentUser = Annotated[User, Depends(get_current_user)]
Events = Annotated[EventService, Depends(get_event_service)]
DbSession = Annotated[Session, Depends(get_session)]
Now = Annotated[Clock, Depends(get_clock)]


@router.get("")
def list_events(user: CurrentUser, events: Events, clock: Now) -> list[EventOut]:
    now = clock.now()
    return [EventOut.from_event(event, now) for event in events.search(EventSearch())]


@router.post("", status_code=201)
def create_event(
    body: NewEventIn, admin: AdminUser, events: Events, session: DbSession, clock: Now
) -> EventOut:
    event = events.create(body.to_details(), seats=body.seats)
    session.commit()
    return EventOut.from_event(event, clock.now())
