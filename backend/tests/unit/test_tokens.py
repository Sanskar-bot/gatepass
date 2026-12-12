from datetime import timedelta

import jwt
import pytest

from app.domain.models import Role, User
from app.security.tokens import JwtTokens, TokenClaims
from tests.unit.fakes import NOW, FixedClock

SECRET = "test-secret-that-is-long-enough-for-hs256"
LIFETIME = timedelta(hours=2)
USER = User(id=7, email="asha@example.com", password_hash="x", role=Role.ADMIN)


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(NOW)


@pytest.fixture
def tokens(clock) -> JwtTokens:
    return JwtTokens(SECRET, clock, LIFETIME)


def test_issue_puts_sub_role_and_exp_in_the_token_and_decode_reads_them(tokens):
    token = tokens.issue(USER)

    assert tokens.decode(token) == TokenClaims(user_id=7, role=Role.ADMIN)
    payload = jwt.decode(token, SECRET, algorithms=["HS256"], options={"verify_exp": False})
    assert payload == {"sub": "7", "role": "admin", "exp": int((NOW + LIFETIME).timestamp())}
