from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String
from sqlalchemy import Enum as EnumSql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pydantic import EmailStr

from database.models.base import Base
from database.models.mixins import CreatedAtMixin
from enums import UserRole

if TYPE_CHECKING:
    from database.models.ticket import Ticket
    from database.models.message import Message
    from database.models.ticket_status_history import TicketStatusHistory


class User(Base, CreatedAtMixin):
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[EmailStr] = mapped_column(
        String(255), nullable=False, unique=True, index=True
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        EnumSql(
            UserRole, values_callable=lambda e: [m.value for m in e], name="user_role"
        ),
        nullable=False,
        default=UserRole.CLIENT,
        index=True,
    )

    refresh_token: Mapped[str | None] = mapped_column(
        String(512), nullable=True, unique=True, index=True
    )
    refresh_token_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        index=True,
    )

    client_tickets: Mapped[list["Ticket"]] = relationship(
        "Ticket",
        back_populates="client",
        foreign_keys="Ticket.client_id",
    )
    operator_tickets: Mapped[list["Ticket"]] = relationship(
        "Ticket",
        back_populates="operator",
        foreign_keys="Ticket.operator_id",
    )
    messages: Mapped[list["Message"]] = relationship(
        "Message",
        back_populates="sender",
    )
    status_changes: Mapped[list["TicketStatusHistory"]] = relationship(
        "TicketStatusHistory",
        back_populates="changed_by_user",
    )
