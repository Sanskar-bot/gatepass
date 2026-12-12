import pytest

from app.domain.errors import BookingNotFound


def test_rejects_cancelling_an_unknown_booking(service):
    with pytest.raises(BookingNotFound):
        service.cancel(user_id=1, booking_id=999)
