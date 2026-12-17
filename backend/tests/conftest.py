"""Shared fixtures for tests.

Provides:
- sync DB fixtures for migration tests
- async DB session + FastAPI app/client fixtures for API integration tests
- factory helpers for users
"""

import os
import sys
from pathlib import Path
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

BACKEND_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = BACKEND_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

# Ensure settings has required security values during tests.
os.environ.setdefault("SECURITY__SECRET_KEY", "test-secret-key")
os.environ.setdefault("SECURITY__ALGORITHM", "HS256")

from core.config import settings  # noqa: E402
from core.security import create_access_token, hash_password  # noqa: E402
from database.database import database  # noqa: E402
from database.models.base import Base  # noqa: E402
from database.models.user import User  # noqa: E402
from enums import UserRole  # noqa: E402


def sync_database_url() -> str:
    """Return the application DSN with the synchronous psycopg2 driver."""
    url = str(settings.database.url)
    for prefix in ("postgresql+asyncpg://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg2://" + url[len(prefix) :]
    return url


def async_database_url() -> str:
    """Return the application DSN with asyncpg driver."""
    url = str(settings.database.url)
    if url.startswith("postgresql+psycopg2://"):
        return "postgresql+asyncpg://" + url[len("postgresql+psycopg2://") :]
    if url.startswith("postgresql://"):
        return "postgresql+asyncpg://" + url[len("postgresql://") :]
    return url


@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(sync_database_url())
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:
        pytest.skip(f"Database is not available: {exc}")
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def db_connection(db_engine):
    with db_engine.connect() as connection:
        yield connection


@pytest_asyncio.fixture(scope="session")
async def async_db_engine():
    engine = create_async_engine(async_database_url(), pool_pre_ping=True)
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:
        await engine.dispose()
        pytest.skip(f"Async database is not available: {exc}")

    # Ensure schema exists for integration tests (idempotent on clean/test DBs).
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine
    await engine.dispose()


@pytest_asyncio.fixture()
async def db_session(async_db_engine) -> AsyncGenerator[AsyncSession, None]:
    """Provide a transactional async session rolled back after each test."""
    async with async_db_engine.connect() as connection:
        transaction = await connection.begin()
        session_factory = async_sessionmaker(
            bind=connection,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
            autocommit=False,
            join_transaction_mode="create_savepoint",
        )
        async with session_factory() as session:
            yield session
            # If test code left transaction in bad state, rollback safely.
            if session.in_transaction():
                await session.rollback()
        if transaction.is_active:
            await transaction.rollback()


@pytest_asyncio.fixture()
async def app(db_session: AsyncSession):
    """FastAPI app with DB dependencies overridden for tests."""
    from fastapi import FastAPI

    from api.auth import router as auth_router
    from api.tickets import router as tickets_router
    from api.messages import router as messages_router
    from api.deps import get_db
    from middlewares import add_middlewares

    test_app = FastAPI()
    add_middlewares(test_app)
    test_app.include_router(auth_router, prefix="/api")
    test_app.include_router(tickets_router, prefix="/api")
    test_app.include_router(messages_router, prefix="/api")

    async def _override_get_db():
        yield db_session

    # Override both the shared get_db dependency and the concrete DB session provider
    # used by core.security.get_current_user.
    test_app.dependency_overrides[get_db] = _override_get_db
    test_app.dependency_overrides[database.get_session] = _override_get_db

    return test_app


@pytest_asyncio.fixture()
async def client(app):
    """Async HTTP client against the test app."""
    try:
        from httpx import ASGITransport, AsyncClient
    except Exception as exc:  # pragma: no cover - depends on env
        pytest.skip(f"httpx is required for API integration tests: {exc}")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


async def create_user(
    session: AsyncSession,
    *,
    name: str,
    email: str,
    password: str = "password123",
    role: UserRole = UserRole.CLIENT,
) -> User:
    user = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        role=role,
    )
    session.add(user)
    await session.flush()
    await session.refresh(user)
    return user


@pytest_asyncio.fixture()
async def client_user(db_session: AsyncSession) -> User:
    return await create_user(
        db_session,
        name="Client User",
        email="client@example.com",
        role=UserRole.CLIENT,
    )


@pytest_asyncio.fixture()
async def operator_user(db_session: AsyncSession) -> User:
    return await create_user(
        db_session,
        name="Operator User",
        email="operator@example.com",
        role=UserRole.OPERATOR,
    )


@pytest_asyncio.fixture()
async def admin_user(db_session: AsyncSession) -> User:
    return await create_user(
        db_session,
        name="Admin User",
        email="admin@example.com",
        role=UserRole.ADMIN,
    )


def auth_headers(user: User) -> dict[str, str]:
    token = create_access_token({"sub": str(user.id)})
    return {"Authorization": f"Bearer {token}"}
