from sqlalchemy.orm import Session

from app.domain.models import Booking


class SqlBookingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, booking: Booking) -> Booking:
        return booking

    def get(self, booking_id: int) -> Booking | None:
        return None
