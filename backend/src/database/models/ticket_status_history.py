from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy import Enum as EnumSql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.models.base import Base
from database.models.mixins import CreatedAtMixin, TicketIdMixin
from enums.ticket import TicketStatus

if TYPE_CHECKING:
    from database.models.ticket import Ticket
    from database.models.user import User


class TicketStatusHistory(Base, CreatedAtMixin, TicketIdMixin):
    old_status: Mapped[TicketStatus | None] = mapped_column(
        EnumSql(
            TicketStatus,
            values_callable=lambda e: [m.value for m in e],
            name="ticket_status",
        ),
        nullable=True,
    )
    new_status: Mapped[TicketStatus] = mapped_column(
        EnumSql(
            TicketStatus,
            values_callable=lambda e: [m.value for m in e],
            name="ticket_status",
        ),
        nullable=False,
        index=True,
    )
    changed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    ticket: Mapped["Ticket"] = relationship("Ticket", back_populates="status_history")
    changed_by_user: Mapped["User | None"] = relationship(
        "User",
        back_populates="status_changes",
    )
