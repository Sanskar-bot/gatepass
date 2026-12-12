from contextlib import AbstractContextManager
from datetime import datetime

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.db.tables import EventRow
from app.domain.errors import DuplicateEventCode
from app.domain.models import Event, EventCategory, EventSearch
from app.repositories.integrity import unique_violation_as


class SqlEventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, event: Event) -> Event:
        row = EventRow(
            code=event.code,
            name=event.name,
            venue=event.venue,
            category=event.category.value,
            starts_at=event.starts_at,
            ticket_price=event.ticket_price,
            seats_available=event.seats_available,
        )
        with _duplicate_code_as_domain_error(self._session, event.code):
            self._session.add(row)
        return event_from_row(row)

    def update(self, event: Event) -> Event:
        # seats_available is left out on purpose: writing back a count read
        # earlier would undo any booking made in between.
        statement = (
            update(EventRow)
            .where(EventRow.id == event.id)
            .values(
                code=event.code,
                name=event.name,
                venue=event.venue,
                category=event.category.value,
                starts_at=event.starts_at,
                ticket_price=event.ticket_price,
            )
        )
        with _duplicate_code_as_domain_error(self._session, event.code):
            self._session.execute(statement)
        return self.get(event.id)

    def delete(self, event_id: int) -> None:
        self._session.execute(delete(EventRow).where(EventRow.id == event_id))

    def search(self, criteria: EventSearch, now: datetime) -> list[Event]:
        statement = select(EventRow).where(EventRow.starts_at > now)
        if criteria.name:
            statement = statement.where(EventRow.name.icontains(criteria.name, autoescape=True))
        if criteria.venue:
            statement = statement.where(EventRow.venue.icontains(criteria.venue, autoescape=True))
        if criteria.category:
            statement = statement.where(EventRow.category == criteria.category.value)
        if criteria.starts_from is not None:
            statement = statement.where(EventRow.starts_at >= criteria.starts_from)
        if criteria.starts_to is not None:
            statement = statement.where(EventRow.starts_at <= criteria.starts_to)
        if criteria.min_price is not None:
            statement = statement.where(EventRow.ticket_price >= criteria.min_price)
        if criteria.max_price is not None:
            statement = statement.where(EventRow.ticket_price <= criteria.max_price)
        statement = statement.order_by(EventRow.starts_at, EventRow.id)
        return [event_from_row(row) for row in self._session.scalars(statement)]

    def try_reserve_seats(self, event_id: int, tickets: int) -> bool:
        # One conditional UPDATE: the check and the subtraction happen in a
        # single statement under the row lock, so two requests can't both see
        # the last seats as free. Reading, checking in Python and writing back
        # sold 6-11 tickets for 5 seats under the concurrency test.
        result = self._session.execute(
            update(EventRow)
            .where(EventRow.id == event_id, EventRow.seats_available >= tickets)
            .values(seats_available=EventRow.seats_available - tickets)
            .execution_options(synchronize_session="fetch")
        )
        return result.rowcount == 1

    def add_seats(self, event_id: int, seats: int) -> None:
        # Incrementing in SQL means a concurrent booking is never overwritten.
        self._session.execute(
            update(EventRow)
            .where(EventRow.id == event_id)
            .values(seats_available=EventRow.seats_available + seats)
        )

    def get(self, event_id: int) -> Event | None:
        row = self._session.get(EventRow, event_id)
        return None if row is None else event_from_row(row)

    def get_by_code(self, code: str) -> Event | None:
        row = self._session.scalars(select(EventRow).where(EventRow.code == code)).one_or_none()
        return None if row is None else event_from_row(row)


def event_from_row(row: EventRow) -> Event:
    return Event(
        id=row.id,
        code=row.code,
        name=row.name,
        venue=row.venue,
        category=EventCategory(row.category),
        starts_at=row.starts_at,
        ticket_price=row.ticket_price,
        seats_available=row.seats_available,
    )


def _duplicate_code_as_domain_error(session: Session, code: str) -> AbstractContextManager[None]:
    duplicate = DuplicateEventCode(f"Event code {code} is already in use.")
    return unique_violation_as(session, "uq_events_code", duplicate)
