from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey
from sqlalchemy import Enum as EnumSql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.models.base import Base
from database.models.mixins import CreatedAtMixin, ClosedAtMixin
from enums.ticket import TicketStatus

if TYPE_CHECKING:
    from database.models.user import User
    from database.models.message import Message
    from database.models.analysis import Analysis
    from database.models.ticket_status_history import TicketStatusHistory


class Ticket(Base, CreatedAtMixin, ClosedAtMixin):
    client_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    operator_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[TicketStatus] = mapped_column(
        EnumSql(
            TicketStatus,
            values_callable=lambda e: [m.value for m in e],
            name="ticket_status",
        ),
        nullable=False,
        default=TicketStatus.NEW,
        index=True,
    )

    client: Mapped["User"] = relationship(
        "User",
        back_populates="client_tickets",
        foreign_keys=[client_id],
    )
    operator: Mapped["User | None"] = relationship(
        "User",
        back_populates="operator_tickets",
        foreign_keys=[operator_id],
    )
    messages: Mapped[list["Message"]] = relationship(
        "Message",
        back_populates="ticket",
        cascade="all, delete-orphan",
    )
    analyses: Mapped[list["Analysis"]] = relationship(
        "Analysis",
        back_populates="ticket",
        cascade="all, delete-orphan",
    )
    status_history: Mapped[list["TicketStatusHistory"]] = relationship(
        "TicketStatusHistory",
        back_populates="ticket",
        cascade="all, delete-orphan",
    )
