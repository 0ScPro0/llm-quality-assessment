"""Application settings loaded from environment variables and backend/.env.

Nested sections are overridden with the ``SECTION__FIELD`` delimiter,
e.g. ``DATABASE__URL`` or ``SERVER__PORT``.
"""

from pathlib import Path
from typing import List

from pydantic import BaseModel, Field, field_validator, PostgresDsn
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
    url: PostgresDsn = Field(
        default=PostgresDsn(
            "postgresql+asyncpg://postgres:postgres@localhost:5432/qa_llm"
        )
    )
    echo: bool = Field(default=False)
    echo_pool: bool = Field(default=False)
    pool_size: int = Field(default=5)
    max_overflow: int = Field(default=10)
    pool_pre_ping: bool = Field(default=True)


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
