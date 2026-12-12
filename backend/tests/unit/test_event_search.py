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
