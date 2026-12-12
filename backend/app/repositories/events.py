from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.tables import EventRow
from app.domain.errors import DuplicateEventCode
from app.domain.models import Event, EventCategory
from app.repositories.integrity import violates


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
        try:
            # A savepoint keeps the outer transaction usable if the insert fails.
            with self._session.begin_nested():
                self._session.add(row)
        except IntegrityError as error:
            if violates(error, "uq_events_code"):
                raise DuplicateEventCode(f"Event code {event.code} is already in use.") from error
            raise
        return _to_event(row)

    def update(self, event: Event) -> Event:
        # seats_available is left out on purpose: writing back a count read
        # earlier would undo any booking made in between.
        self._session.execute(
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
        return self.get(event.id)

    def get(self, event_id: int) -> Event | None:
        row = self._session.get(EventRow, event_id)
        return None if row is None else _to_event(row)

    def get_by_code(self, code: str) -> Event | None:
        row = self._session.scalars(select(EventRow).where(EventRow.code == code)).one_or_none()
        return None if row is None else _to_event(row)


def _to_event(row: EventRow) -> Event:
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
