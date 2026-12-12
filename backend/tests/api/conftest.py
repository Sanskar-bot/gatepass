from datetime import UTC, datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.dependencies import get_session
from app.config import Settings
from app.main import create_app
from tests.unit.fakes import FixedClock

# API tests run at a fixed time so "upcoming" and token expiry never drift.
API_NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)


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
