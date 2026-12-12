from dataclasses import replace
from datetime import timedelta
from decimal import Decimal

from app.domain.models import Event, EventCategory, EventDetails
from tests.unit.fakes import NOW

DETAILS = EventDetails(
    code="BLR-DEVCONF-0214",
    name="Bengaluru Dev Conference",
    venue="NIMHANS Convention Centre",
    category=EventCategory.CONFERENCE,
    starts_at=NOW + timedelta(days=30),
    ticket_price=Decimal("1500.00"),
)


def details(**changes) -> EventDetails:
    return replace(DETAILS, **changes)


def test_create_saves_the_event(event_service, events):
    event = event_service.create(details(), seats=200)

    expected = Event(
        id=1,
        code="BLR-DEVCONF-0214",
        name="Bengaluru Dev Conference",
        venue="NIMHANS Convention Centre",
        category=EventCategory.CONFERENCE,
        starts_at=NOW + timedelta(days=30),
        ticket_price=Decimal("1500.00"),
        seats_available=200,
    )
    assert event == expected
    assert events.all() == [expected]
