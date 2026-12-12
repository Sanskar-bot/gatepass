from app.api.errors import STATUS_BY_ERROR
from app.domain.errors import DomainError


def _all_subclasses(cls: type) -> set[type]:
    found = set()
    for sub in cls.__subclasses__():
        found |= {sub} | _all_subclasses(sub)
    return found


def test_every_domain_error_has_an_http_status():
    missing = {cls.__name__ for cls in _all_subclasses(DomainError)} - {
        cls.__name__ for cls in STATUS_BY_ERROR
    }

    assert missing == set()
