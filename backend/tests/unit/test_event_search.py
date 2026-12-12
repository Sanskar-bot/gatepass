from datetime import timedelta
from decimal import Decimal

import pytest

from app.domain.errors import InvalidSearchRange
from app.domain.models import EventSearch
from tests.unit.fakes import NOW


@pytest.mark.parametrize(
    "bounds",
    [
        {"starts_from": NOW + timedelta(days=2), "starts_to": NOW + timedelta(days=1)},
        {"min_price": Decimal("900"), "max_price": Decimal("500")},
    ],
    ids=["dates", "prices"],
)
def test_rejects_a_range_given_back_to_front(bounds):
    with pytest.raises(InvalidSearchRange):
        EventSearch(**bounds)


def test_accepts_a_range_whose_ends_are_equal():
    search = EventSearch(
        starts_from=NOW, starts_to=NOW, min_price=Decimal("500"), max_price=Decimal("500")
    )

    assert search.min_price == search.max_price
