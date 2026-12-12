from datetime import UTC, datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.dependencies import get_session
from app.config import Settings
from app.domain.models import Role, User
from app.main import create_app
from app.repositories.users import SqlUserRepository
from app.security.passwords import BcryptPasswordHasher
from tests.unit.fakes import FixedClock

# API tests run at a fixed time so "upcoming" and token expiry never drift.
API_NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)
PASSWORD = "correct horse"


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(API_NOW)


@pytest.fixture
def app(session, clock) -> FastAPI:
    settings = Settings(jwt_secret="test-secret-that-is-long-enough-for-hs256", bcrypt_rounds=4)
    app = create_app(settings, clock=clock)
    app.dependency_overrides[get_session] = lambda: session
    return app


@pytest.fixture
def client(app) -> TestClient:
    return TestClient(app)


@pytest.fixture
def login_as(client, session):
    """Create a user with the given role and return headers carrying their token."""

    def _login_as(email: str = "asha@example.com", role: Role = Role.USER) -> dict[str, str]:
        hasher = BcryptPasswordHasher(rounds=4)
        SqlUserRepository(session).add(
            User(id=None, email=email, password_hash=hasher.hash(PASSWORD), role=role)
        )
        response = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _login_as


@pytest.fixture
def user_headers(login_as) -> dict[str, str]:
    return login_as("asha@example.com")


@pytest.fixture
def admin_headers(login_as) -> dict[str, str]:
    return login_as("admin@gatepass.dev", Role.ADMIN)
