"""Application settings loaded from environment variables and backend/.env.

Nested sections are overridden with the ``SECTION__FIELD`` delimiter,
e.g. ``DATABASE__URL`` or ``SERVER__PORT``.
"""

from pathlib import Path
from typing import List

from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent.parent.parent  # backend


class ServerConfig(BaseModel):
    """HTTP server and CORS configuration."""

    host: str = Field(default="127.0.0.1")
    port: int = Field(default=8000)
    reload: bool = Field(default=False)

    @property
    def cors_origins(self) -> List[str]:
        """Origins allowed by CORS: the backend itself and the Vite dev server."""
        return [
            f"http://{self.host}:{self.port}",
            "http://localhost:8000",
            "http://0.0.0.0:8000",
            "http://localhost:5173",
            "http://0.0.0.0:5173",
        ]


class DatabaseConfig(BaseModel):
    """SQLAlchemy engine and SQLite-specific configuration."""

    # Plain str instead of PostgresDsn: production uses SQLite.
    url: str = Field(default="sqlite+aiosqlite:///./database.db")
    echo: bool = Field(default=False)
    echo_pool: bool = Field(default=False)
    pool_size: int = Field(default=5)
    max_overflow: int = Field(default=10)
    pool_pre_ping: bool = Field(default=True)

    # SQLite-specific
    sqlite_journal_mode: str = Field(default="WAL")
    sqlite_busy_timeout: int = Field(default=5000)

    @field_validator("url")
    @classmethod
    def _resolve_sqlite_path(cls, value: str) -> str:
        """
        Anchor relative SQLite paths to backend/ instead of the CWD.

        This matters when running via uvicorn/PyInstaller from different
        working directories: the application and Alembic must open the
        same database file.
        """
        if not value.startswith("sqlite"):
            return value

        prefix, separator, db_path = value.partition(":///")
        if not separator or db_path.startswith(":"):
            return value  # Leave :memory: and other special names untouched.

        path = Path(db_path).expanduser()
        if not path.is_absolute():
            path = BASE_DIR / path

        return f"{prefix}:///{path.resolve().as_posix()}"

    @property
    def is_sqlite(self) -> bool:
        """Whether the configured URL points to SQLite."""
        return self.url.startswith("sqlite")

    @property
    def sync_url(self) -> str:
        """URL for the synchronous Alembic engine."""
        return self.url.replace("sqlite+aiosqlite", "sqlite", 1)


class AIConfig(BaseModel):
    """Placeholder for future AI provider settings."""

    pass


class Settings(BaseSettings):
    """Root settings object composed of the nested configuration sections."""

    server: ServerConfig = ServerConfig()
    ai: AIConfig = AIConfig()
    database: DatabaseConfig = DatabaseConfig()

    model_config = SettingsConfigDict(
        env_nested_delimiter="__",
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


# Shared settings instance used across the application.
settings = Settings()
