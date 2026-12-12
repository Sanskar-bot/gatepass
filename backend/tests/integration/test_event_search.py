from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from app.domain.models import Event, EventCategory, EventSearch
from app.repositories.events import SqlEventRepository

NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)


def add(events: SqlEventRepository, code: str, **changes) -> Event:
    fields = {
        "id": None,
        "code": code,
        "name": f"Event {code}",
        "venue": "Somewhere",
        "category": EventCategory.CONCERT,
        "starts_at": NOW + timedelta(days=1),
        "ticket_price": Decimal("500.00"),
        "seats_available": 50,
    }
    return events.add(Event(**(fields | changes)))


@pytest.fixture
def events(session) -> SqlEventRepository:
    return SqlEventRepository(session)


def codes(found: list[Event]) -> list[str]:
    return [event.code for event in found]


def test_without_filters_returns_upcoming_events_soonest_first(events):
    add(events, "LATER", starts_at=NOW + timedelta(days=9))
    add(events, "PAST", starts_at=NOW - timedelta(days=1))
    add(events, "STARTING-NOW", starts_at=NOW)
    add(events, "SOON", starts_at=NOW + timedelta(hours=1))

    found = events.search(EventSearch(), now=NOW)

    assert codes(found) == ["SOON", "LATER"]


@pytest.mark.parametrize("field", ["name", "venue"])
def test_text_filters_match_part_of_the_text_ignoring_case(events, field):
    add(events, "HIT", **{field: "Prithvi Theatre, Juhu"})
    add(events, "MISS", **{field: "Phoenix Arena"})

    found = events.search(EventSearch(**{field: "THEATRE"}), now=NOW)

    assert codes(found) == ["HIT"]


def test_category_filter_matches_exactly(events):
    add(events, "PLAY", category=EventCategory.THEATRE)
    add(events, "GIG", category=EventCategory.CONCERT)

    found = events.search(EventSearch(category=EventCategory.THEATRE), now=NOW)

    assert codes(found) == ["PLAY"]


def test_date_range_includes_both_ends(events):
    start, end = NOW + timedelta(days=2), NOW + timedelta(days=5)
    second = timedelta(seconds=1)
    add(events, "BEFORE", starts_at=start - second)
    add(events, "ON-START", starts_at=start)
    add(events, "ON-END", starts_at=end)
    add(events, "AFTER", starts_at=end + second)

    found = events.search(EventSearch(starts_from=start, starts_to=end), now=NOW)

    assert codes(found) == ["ON-START", "ON-END"]


def test_price_range_includes_both_ends(events):
    add(events, "CHEAPER", ticket_price=Decimal("499.99"), starts_at=NOW + timedelta(days=1))
    add(events, "ON-MIN", ticket_price=Decimal("500.00"), starts_at=NOW + timedelta(days=2))
    add(events, "ON-MAX", ticket_price=Decimal("1000.00"), starts_at=NOW + timedelta(days=3))
    add(events, "DEARER", ticket_price=Decimal("1000.01"), starts_at=NOW + timedelta(days=4))

    found = events.search(
        EventSearch(min_price=Decimal("500"), max_price=Decimal("1000")), now=NOW
    )

    assert codes(found) == ["ON-MIN", "ON-MAX"]


def test_filters_combine_with_and(events):
    add(events, "ALL-MATCH", name="Jazz by the Lake", category=EventCategory.CONCERT)
    add(events, "WRONG-CATEGORY", name="Jazz History Talk", category=EventCategory.CONFERENCE)
    add(events, "WRONG-NAME", name="Rock Night", category=EventCategory.CONCERT)

    found = events.search(EventSearch(name="jazz", category=EventCategory.CONCERT), now=NOW)

    assert codes(found) == ["ALL-MATCH"]


def test_a_literal_percent_sign_is_not_a_wildcard(events):
    add(events, "LITERAL", name="50% off comedy night")
    add(events, "OTHER", name="500 laughs")

    found = events.search(EventSearch(name="50%"), now=NOW)

    assert codes(found) == ["LITERAL"]
