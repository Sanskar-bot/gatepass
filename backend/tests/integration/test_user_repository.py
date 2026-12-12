import pytest

from app.domain.errors import DuplicateEmail
from app.domain.models import Role, User
from app.repositories.users import SqlUserRepository


def new_user(**changes) -> User:
    fields = {
        "id": None,
        "email": "asha@example.com",
        "password_hash": "$2b$12$not-a-real-hash",
        "role": Role.USER,
    }
    return User(**(fields | changes))


@pytest.fixture
def users(session) -> SqlUserRepository:
    return SqlUserRepository(session)


def test_add_then_load_by_id_and_by_email(users):
    saved = users.add(new_user())

    assert users.get(saved.id) == new_user(id=saved.id)
    assert users.get_by_email("asha@example.com") == new_user(id=saved.id)


def test_add_turns_a_duplicate_email_into_a_domain_error(users):
    first = users.add(new_user(email="asha@example.com"))

    with pytest.raises(DuplicateEmail):
        users.add(new_user(email="asha@example.com"))

    assert users.get_by_email("asha@example.com") == first
