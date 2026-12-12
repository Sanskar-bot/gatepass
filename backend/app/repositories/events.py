from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.tables import EventRow
from app.domain.models import Event, EventCategory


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
        self._session.add(row)
        self._session.flush()
        return _to_event(row)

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
