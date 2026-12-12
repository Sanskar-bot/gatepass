from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import AwareDatetime
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_clock,
    get_current_user,
    get_event_service,
    get_session,
    require_admin,
)
from app.api.schemas import AddSeatsIn, EventIn, EventOut, NewEventIn
from app.domain.models import EventCategory, EventSearch, User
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


# Declared before any /{event_id} route so "search" is never read as an id.
@router.get("/search")
def search_events(
    user: CurrentUser,
    events: Events,
    clock: Now,
    name: str | None = None,
    venue: str | None = None,
    category: EventCategory | None = None,
    starts_from: AwareDatetime | None = None,
    starts_to: AwareDatetime | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
) -> list[EventOut]:
    criteria = EventSearch(
        name=name,
        venue=venue,
        category=category,
        starts_from=starts_from,
        starts_to=starts_to,
        min_price=min_price,
        max_price=max_price,
    )
    now = clock.now()
    return [EventOut.from_event(event, now) for event in events.search(criteria)]


@router.post("", status_code=201)
def create_event(
    body: NewEventIn, admin: AdminUser, events: Events, session: DbSession, clock: Now
) -> EventOut:
    event = events.create(body.to_details(), seats=body.seats)
    session.commit()
    return EventOut.from_event(event, clock.now())


@router.put("/{event_id}")
def update_event(
    event_id: int, body: EventIn, admin: AdminUser, events: Events, session: DbSession, clock: Now
) -> EventOut:
    event = events.update(event_id, body.to_details())
    session.commit()
    return EventOut.from_event(event, clock.now())


@router.delete("/{event_id}", status_code=204)
def delete_event(event_id: int, admin: AdminUser, events: Events, session: DbSession) -> None:
    events.delete(event_id)
    session.commit()


@router.post("/{event_id}/add-seats")
def add_seats(
    event_id: int,
    body: AddSeatsIn,
    admin: AdminUser,
    events: Events,
    session: DbSession,
    clock: Now,
) -> EventOut:
    event = events.add_seats(event_id, body.seats)
    session.commit()
    return EventOut.from_event(event, clock.now())
