"""Reusable column mixins for ORM models."""

import inflection
from datetime import datetime

from sqlalchemy import Integer, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, declarative_mixin, declared_attr, mapped_column


class CommonMixin:
    """Primary key and automatic snake_case plural table names."""

    @declared_attr.directive
    @classmethod
    def __tablename__(cls) -> str:
        # DocumentChunk -> document_chunk -> document_chunks
        return inflection.pluralize(inflection.underscore(cls.__name__))

    id: Mapped[int] = mapped_column(Integer, primary_key=True)


class CreatedAtMixin:
    """Creation timestamp, set by the database and indexed."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )


class UpdatedAtMixin:
    """Last-update timestamp, refreshed on every ORM update."""

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class ClosedAtMixin:
    """Optional close timestamp; NULL means the row is still open."""

    closed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        index=True,
    )


class DurationMixin:
    """Execution duration in milliseconds (defaults to 0)."""

    duration: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


@declarative_mixin
class TicketIdMixin:
    """Foreign key to tickets.id (indexed)."""

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
