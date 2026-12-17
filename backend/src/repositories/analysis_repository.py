"""Repository for LLM analysis records and analysis statistics.

Repositories flush but never commit: commit/rollback is the service layer's
responsibility.
"""

from datetime import datetime
from typing import Any, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.log import log_database_queries
from database.models.analysis import Analysis
from database.models.ticket import Ticket
from enums.analysis import AnalysisStatus, AnalysisType
from repositories.base_repository import BaseRepository
from schemas import CreateAnalysis, UpdateAnalysis


class AnalysisRepository(BaseRepository[Analysis, CreateAnalysis, UpdateAnalysis]):
    """CRUD repository for analyses (no commit; caller owns transactions)."""

    @log_database_queries
    async def get_by_ticket(
        self,
        session: AsyncSession,
        *,
        ticket_id: int,
        analysis_type: Optional[AnalysisType] = None,
        status: Optional[AnalysisStatus] = None,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[Analysis]:
        """
        Get ticket analyses (newest first by default).

        Args:
            session: Database session
            ticket_id: Ticket id
            analysis_type: Optional analysis type filter
            status: Optional analysis status filter
            skip: Skip number of analyses
            limit: Limit number of analyses
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of ticket analyses
        """
        query = select(self.model).where(self.model.ticket_id == ticket_id)

        if analysis_type is not None:
            query = query.where(self.model.type == analysis_type)

        if status is not None:
            query = query.where(self.model.status == status)

        if order_by is None:
            order_by = self.model.created_at.desc()

        query = query.order_by(order_by).offset(skip).limit(limit)
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_latest_by_ticket(
        self,
        session: AsyncSession,
        *,
        ticket_id: int,
        analysis_type: Optional[AnalysisType] = None,
        status: Optional[AnalysisStatus] = None,
        relationships: Optional[List[str]] = None,
    ) -> Optional[Analysis]:
        """
        Get the latest analysis of a ticket matching the given filters.

        Args:
            session: Database session
            ticket_id: Ticket id
            analysis_type: Optional analysis type filter
            status: Optional analysis status filter
            relationships: List of relationship names to load

        Returns:
            Latest analysis or None if not found
        """
        query = select(self.model).where(self.model.ticket_id == ticket_id)

        if analysis_type is not None:
            query = query.where(self.model.type == analysis_type)

        if status is not None:
            query = query.where(self.model.status == status)

        query = query.order_by(
            self.model.created_at.desc(), self.model.id.desc()
        ).limit(1)
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return result.scalar_one_or_none()

    @log_database_queries
    async def get_completed_final(
        self,
        session: AsyncSession,
        *,
        ticket_id: int,
        relationships: Optional[List[str]] = None,
    ) -> Optional[Analysis]:
        """
        Get the latest successfully completed final analysis of a ticket.

        Args:
            session: Database session
            ticket_id: Ticket id
            relationships: List of relationship names to load

        Returns:
            Completed final analysis or None if not found
        """
        return await self.get_latest_by_ticket(
            session,
            ticket_id=ticket_id,
            analysis_type=AnalysisType.FINAL,
            status=AnalysisStatus.COMPLETED,
            relationships=relationships,
        )

    @log_database_queries
    async def has_completed_final(
        self, session: AsyncSession, *, ticket_id: int
    ) -> bool:
        """
        Check whether a ticket already has a completed final analysis.

        Used to avoid creating duplicate final reports for repeated close
        events.

        Args:
            session: Database session
            ticket_id: Ticket id

        Returns:
            bool: True if a completed final analysis exists, False otherwise
        """
        result = await session.execute(
            select(self.model.id)
            .where(self.model.ticket_id == ticket_id)
            .where(self.model.type == AnalysisType.FINAL)
            .where(self.model.status == AnalysisStatus.COMPLETED)
            .limit(1)
        )
        return result.scalar_one_or_none() is not None

    @log_database_queries
    async def get_pending(
        self,
        session: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        relationships: Optional[List[str]] = None,
    ) -> List[Analysis]:
        """
        Get analyses waiting to be processed (oldest first).

        Args:
            session: Database session
            skip: Skip number of analyses
            limit: Limit number of analyses
            relationships: List of relationship names to load

        Returns:
            List of pending analyses
        """
        query = (
            select(self.model)
            .where(self.model.status == AnalysisStatus.PENDING)
            .order_by(self.model.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def count_by_ticket(
        self,
        session: AsyncSession,
        *,
        ticket_id: int,
        analysis_type: Optional[AnalysisType] = None,
        status: Optional[AnalysisStatus] = None,
    ) -> int:
        """
        Count analyses of a ticket.

        Args:
            session: Database session
            ticket_id: Ticket id
            analysis_type: Optional analysis type filter
            status: Optional analysis status filter

        Returns:
            int: Analyses count
        """
        query = (
            select(func.count())
            .select_from(self.model)
            .where(self.model.ticket_id == ticket_id)
        )

        if analysis_type is not None:
            query = query.where(self.model.type == analysis_type)

        if status is not None:
            query = query.where(self.model.status == status)

        result = await session.execute(query)
        return result.scalar_one()

    @log_database_queries
    async def count_by_status(
        self, session: AsyncSession, *, status: AnalysisStatus
    ) -> int:
        """
        Count analyses with the given status.

        Args:
            session: Database session
            status: Analysis status

        Returns:
            int: Analyses count
        """
        result = await session.execute(
            select(func.count())
            .select_from(self.model)
            .where(self.model.status == status)
        )
        return result.scalar_one()

    @log_database_queries
    async def get_average_score(
        self,
        session: AsyncSession,
        *,
        operator_id: Optional[int] = None,
        from_at: Optional[datetime] = None,
        to_at: Optional[datetime] = None,
    ) -> Optional[float]:
        """
        Get the average score of completed final analyses.

        Only successfully completed final analyses with a score are counted,
        so tickets without an analysis are not treated as zero scores.

        Args:
            session: Database session
            operator_id: Optional operator user id (None for overall average)
            from_at: Optional lower bound for analysis created_at
            to_at: Optional upper bound for analysis created_at

        Returns:
            Average score or None if there are no matching analyses
        """
        query = (
            select(func.avg(self.model.score))
            .select_from(self.model)
            .join(Ticket, self.model.ticket_id == Ticket.id)
            .where(self.model.type == AnalysisType.FINAL)
            .where(self.model.status == AnalysisStatus.COMPLETED)
            .where(self.model.score.is_not(None))
        )

        if operator_id is not None:
            query = query.where(Ticket.operator_id == operator_id)

        if from_at is not None:
            query = query.where(self.model.created_at >= from_at)

        if to_at is not None:
            query = query.where(self.model.created_at <= to_at)

        result = await session.execute(query)
        value = result.scalar_one_or_none()

        return float(value) if value is not None else None
