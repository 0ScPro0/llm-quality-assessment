from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy import Enum as EnumSql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.models.base import Base
from database.models.mixins import CreatedAtMixin, TicketIdMixin
from enums.analysis import AnalysisStatus, AnalysisType

if TYPE_CHECKING:
    from database.models.ticket import Ticket
    from database.models.analysis_criterion import AnalysisCriterion


class Analysis(Base, CreatedAtMixin, TicketIdMixin):
    type: Mapped[AnalysisType] = mapped_column(
        EnumSql(
            AnalysisType,
            values_callable=lambda e: [m.value for m in e],
            name="analysis_type",
        ),
        nullable=False,
        default=AnalysisType.FINAL,
        index=True,
    )
    status: Mapped[AnalysisStatus] = mapped_column(
        EnumSql(
            AnalysisStatus,
            values_callable=lambda e: [m.value for m in e],
            name="analysis_status",
        ),
        nullable=False,
        default=AnalysisStatus.PENDING,
        index=True,
    )
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    model: Mapped[str | None] = mapped_column(String(255), nullable=True)
    rubric_version: Mapped[str | None] = mapped_column(String(50), nullable=True)

    ticket: Mapped["Ticket"] = relationship("Ticket", back_populates="analyses")
    criteria: Mapped[list["AnalysisCriterion"]] = relationship(
        "AnalysisCriterion",
        back_populates="analysis",
        cascade="all, delete-orphan",
    )
