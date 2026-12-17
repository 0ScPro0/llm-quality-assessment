"""Repository for LLM analysis criteria and their scores.

Repositories flush but never commit: commit/rollback is the service layer's
responsibility.
"""

from typing import Any, Dict, List, Optional

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.log import log_database_queries
from database.models.analysis_criterion import AnalysisCriterion
from repositories.base_repository import BaseRepository
from schemas import CreateAnalysisCriterion, UpdateAnalysisCriterion


class AnalysisCriterionRepository(
    BaseRepository[AnalysisCriterion, CreateAnalysisCriterion, UpdateAnalysisCriterion]
):
    """CRUD repository for analysis criteria (no commit; caller owns transactions)."""

    @log_database_queries
    async def get_by_analysis(
        self,
        session: AsyncSession,
        *,
        analysis_id: int,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[AnalysisCriterion]:
        """
        Get criteria of an analysis.

        Args:
            session: Database session
            analysis_id: Analysis id
            skip: Skip number of criteria
            limit: Limit number of criteria
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of analysis criteria
        """
        if order_by is None:
            order_by = self.model.id

        query = (
            select(self.model)
            .where(self.model.analysis_id == analysis_id)
            .order_by(order_by)
            .offset(skip)
            .limit(limit)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_by_analysis_and_criterion(
        self,
        session: AsyncSession,
        *,
        analysis_id: int,
        criterion: str,
        relationships: Optional[List[str]] = None,
    ) -> Optional[AnalysisCriterion]:
        """
        Get a single criterion of an analysis by its code.

        Args:
            session: Database session
            analysis_id: Analysis id
            criterion: Criterion code
            relationships: List of relationship names to load

        Returns:
            Analysis criterion or None if not found
        """
        query = (
            select(self.model)
            .where(self.model.analysis_id == analysis_id)
            .where(self.model.criterion == criterion)
            .limit(1)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return result.scalar_one_or_none()

    @log_database_queries
    async def get_by_criterion(
        self,
        session: AsyncSession,
        *,
        criterion: str,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[AnalysisCriterion]:
        """
        Get criteria with the given code across all analyses.

        Args:
            session: Database session
            criterion: Criterion code
            skip: Skip number of criteria
            limit: Limit number of criteria
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of analysis criteria
        """
        if order_by is None:
            order_by = self.model.id

        query = (
            select(self.model)
            .where(self.model.criterion == criterion)
            .order_by(order_by)
            .offset(skip)
            .limit(limit)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def create_many(
        self,
        session: AsyncSession,
        *,
        analysis_id: int,
        criteria: List[Dict[str, Any]],
    ) -> List[AnalysisCriterion]:
        """
        Create several criteria of an analysis in one batch.
        Does not commit — caller (service layer) is responsible for commit/rollback.

        Args:
            session: Database session
            analysis_id: Analysis id
            criteria: List of criterion data

        Returns:
            List of created analysis criteria
        """
        database_objects = [
            self.model(**{**criterion, "analysis_id": analysis_id})
            for criterion in criteria
        ]
        session.add_all(database_objects)
        await session.flush()
        return database_objects

    @log_database_queries
    async def delete_by_analysis(
        self, session: AsyncSession, *, analysis_id: int
    ) -> int:
        """
        Delete all criteria of an analysis.
        Does not commit — caller (service layer) is responsible for commit/rollback.

        Args:
            session: Database session
            analysis_id: Analysis id

        Returns:
            int: Number of deleted criteria
        """
        result = await session.execute(
            delete(self.model).where(self.model.analysis_id == analysis_id)
        )
        return result.rowcount or 0

    @log_database_queries
    async def count_by_analysis(
        self, session: AsyncSession, *, analysis_id: int
    ) -> int:
        """
        Count criteria of an analysis.

        Args:
            session: Database session
            analysis_id: Analysis id

        Returns:
            int: Criteria count
        """
        result = await session.execute(
            select(func.count())
            .select_from(self.model)
            .where(self.model.analysis_id == analysis_id)
        )
        return result.scalar_one()
