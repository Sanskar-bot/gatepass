from sqlalchemy import exists, select, update
from sqlalchemy.orm import Session

from app.db.tables import BookingRow, EventRow
from app.domain.models import Booking, BookingStatus, Event
from app.repositories.events import event_from_row


class SqlBookingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, booking: Booking) -> Booking:
        row = BookingRow(
            user_id=booking.user_id,
            event_id=booking.event_id,
            tickets=booking.tickets,
            total_price=booking.total_price,
            booked_at=booking.booked_at,
            status=booking.status.value,
        )
        self._session.add(row)
        self._session.flush()
        return _to_booking(row)

    def get(self, booking_id: int) -> Booking | None:
        row = self._session.get(BookingRow, booking_id)
        return None if row is None else _to_booking(row)

    def exists_for_event(self, event_id: int) -> bool:
        statement = select(exists().where(BookingRow.event_id == event_id))
        return bool(self._session.scalar(statement))

    def list_for_user(self, user_id: int) -> list[tuple[Booking, Event]]:
        statement = (
            select(BookingRow, EventRow)
            .join(EventRow, BookingRow.event_id == EventRow.id)
            .where(BookingRow.user_id == user_id)
            .order_by(BookingRow.booked_at.desc(), BookingRow.id.desc())
        )
        return [
            (_to_booking(booking), event_from_row(event))
            for booking, event in self._session.execute(statement)
        ]

    def try_mark_cancelled(self, booking_id: int) -> bool:
        # Same pattern as seat reservation: only a confirmed booking can move,
        # and only one of several racing requests can be the one that moves it.
        result = self._session.execute(
            update(BookingRow)
            .where(
                BookingRow.id == booking_id,
                BookingRow.status == BookingStatus.CONFIRMED.value,
            )
            .values(status=BookingStatus.CANCELLED.value)
            .execution_options(synchronize_session="fetch")
        )
        return result.rowcount == 1


def _to_booking(row: BookingRow) -> Booking:
    return Booking(
        id=row.id,
        user_id=row.user_id,
        event_id=row.event_id,
        tickets=row.tickets,
        total_price=row.total_price,
        booked_at=row.booked_at,
        status=BookingStatus(row.status),
    )
