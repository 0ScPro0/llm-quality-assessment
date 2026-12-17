"""Shared fixtures for integration tests against the Docker database."""

import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine

BACKEND_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = BACKEND_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from core.config import settings  # noqa: E402


def sync_database_url() -> str:
    """Return the application DSN with the synchronous psycopg2 driver."""
    url = str(settings.database.url)
    for prefix in ("postgresql+asyncpg://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg2://" + url[len(prefix) :]
    return url


@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(sync_database_url())
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def db_connection(db_engine):
    with db_engine.connect() as connection:
        yield connection
