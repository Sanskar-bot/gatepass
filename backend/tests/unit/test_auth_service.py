import pytest

from app.domain.errors import (
    DuplicateEmail,
    InvalidCredentials,
    InvalidEmail,
    InvalidPassword,
)
from app.domain.models import Role, User
from app.services.auth_service import LoginResult


def test_register_stores_a_password_hash_and_the_user_role(auth_service, users):
    user = auth_service.register(email="asha@example.com", password="correct horse")

    expected = User(
        id=1, email="asha@example.com", password_hash="hashed:correct horse", role=Role.USER
    )
    assert user == expected
    assert users.all() == [expected]


def test_register_trims_and_lower_cases_the_email(auth_service):
    user = auth_service.register(email="  Asha@Example.COM ", password="correct horse")

    assert user.email == "asha@example.com"


def test_register_rejects_an_email_already_used_in_any_letter_case(auth_service, users):
    auth_service.register(email="asha@example.com", password="correct horse")

    with pytest.raises(DuplicateEmail):
        auth_service.register(email="ASHA@example.com", password="another pass")

    assert len(users.all()) == 1


@pytest.mark.parametrize("password", ["", "seven77"])
def test_register_rejects_a_password_shorter_than_8_characters(auth_service, users, password):
    with pytest.raises(InvalidPassword):
        auth_service.register(email="asha@example.com", password=password)

    assert users.all() == []


def test_register_accepts_a_password_of_exactly_8_characters(auth_service):
    user = auth_service.register(email="asha@example.com", password="eight888")

    assert user.id is not None


@pytest.mark.parametrize(
    "email", ["", "asha", "asha@", "@example.com", "asha@example", "a b@example.com"]
)
def test_register_rejects_an_email_without_a_plausible_shape(auth_service, email):
    with pytest.raises(InvalidEmail):
        auth_service.register(email=email, password="correct horse")


def test_login_returns_the_user_and_a_token(auth_service):
    user = auth_service.register(email="asha@example.com", password="correct horse")

    result = auth_service.login(email=" Asha@Example.com", password="correct horse")

    assert result == LoginResult(user=user, token=f"token-for-{user.id}")


@pytest.mark.parametrize(
    ("email", "password"),
    [("asha@example.com", "wrong password"), ("nobody@example.com", "correct horse")],
    ids=["wrong-password", "unknown-email"],
)
def test_login_gives_the_same_error_for_wrong_password_and_unknown_email(
    auth_service, email, password
):
    auth_service.register(email="asha@example.com", password="correct horse")

    with pytest.raises(InvalidCredentials) as caught:
        auth_service.login(email=email, password=password)

    assert caught.value.message == "Email or password is incorrect."


@pytest.mark.parametrize("password", ["a" * 73, "पासवर्ड" * 4], ids=["73-ascii", "84-bytes-hindi"])
def test_register_rejects_a_password_longer_than_72_bytes(auth_service, users, password):
    with pytest.raises(InvalidPassword):
        auth_service.register(email="asha@example.com", password=password)

    assert users.all() == []
