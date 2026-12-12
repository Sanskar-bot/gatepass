from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.config import Settings
from app.db.session import make_engine

BACKEND_DIR = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    url = Settings().test_database_url
    if not url:
        pytest.skip("TEST_DATABASE_URL is not set; integration tests need Postgres.")
    # Build the schema through the real migrations, so they are tested too.
    alembic_config = Config()
    alembic_config.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    alembic_config.set_main_option("sqlalchemy.url", url)
    command.downgrade(alembic_config, "base")
    command.upgrade(alembic_config, "head")
    engine = make_engine(url)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """A session whose work is rolled back after each test."""
    with engine.connect() as connection:
        transaction = connection.begin()
        # Savepoints let code under test commit or roll back its own nested
        # transactions without ending the outer one.
        session = Session(bind=connection, join_transaction_mode="create_savepoint")
        yield session
        session.close()
        transaction.rollback()
