"""Repository for ticket records and ticket queue/statistics queries.

Repositories flush but never commit: commit/rollback is the service layer's
responsibility.
"""

from datetime import datetime
from typing import Any, List, Optional

from sqlalchemy import func, select, Select
from sqlalchemy.ext.asyncio import AsyncSession

from core.log import log_database_queries
from database.models.ticket import Ticket
from enums.ticket import TicketStatus
from repositories.base_repository import BaseRepository
from schemas import CreateTicket, UpdateTicket


class TicketRepository(BaseRepository[Ticket, CreateTicket, UpdateTicket]):
    """CRUD repository for tickets (no commit; caller owns transactions)."""

    @log_database_queries
    async def get_queue(
        self,
        session: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        relationships: Optional[List[str]] = None,
    ) -> List[Ticket]:
        """
        Get unassigned new tickets available to operators (oldest first).

        Args:
            session: Database session
            skip: Skip number of tickets
            limit: Limit number of tickets
            relationships: List of relationship names to load

        Returns:
            List of tickets waiting for an operator
        """
        query = (
            select(self.model)
            .where(self.model.status == TicketStatus.NEW)
            .where(self.model.operator_id.is_(None))
            .order_by(self.model.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_by_client(
        self,
        session: AsyncSession,
        *,
        client_id: int,
        status: Optional[TicketStatus] = None,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[Ticket]:
        """
        Get tickets created by a client (newest first by default).

        Args:
            session: Database session
            client_id: Client user id
            status: Optional status filter
            skip: Skip number of tickets
            limit: Limit number of tickets
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of client tickets
        """
        query = select(self.model).where(self.model.client_id == client_id)

        if status is not None:
            query = query.where(self.model.status == status)

        if order_by is None:
            order_by = self.model.created_at.desc()

        query = query.order_by(order_by).offset(skip).limit(limit)
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_by_operator(
        self,
        session: AsyncSession,
        *,
        operator_id: int,
        status: Optional[TicketStatus] = None,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[Ticket]:
        """
        Get tickets assigned to an operator (newest first by default).

        Args:
            session: Database session
            operator_id: Operator user id
            status: Optional status filter
            skip: Skip number of tickets
            limit: Limit number of tickets
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of operator tickets
        """
        query = select(self.model).where(self.model.operator_id == operator_id)

        if status is not None:
            query = query.where(self.model.status == status)

        if order_by is None:
            order_by = self.model.created_at.desc()

        query = query.order_by(order_by).offset(skip).limit(limit)
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_active_by_operator(
        self,
        session: AsyncSession,
        *,
        operator_id: int,
        skip: int = 0,
        limit: int = 100,
        relationships: Optional[List[str]] = None,
    ) -> List[Ticket]:
        """
        Get not closed tickets of an operator (oldest first).

        Args:
            session: Database session
            operator_id: Operator user id
            skip: Skip number of tickets
            limit: Limit number of tickets
            relationships: List of relationship names to load

        Returns:
            List of active operator tickets
        """
        query = (
            select(self.model)
            .where(self.model.operator_id == operator_id)
            .where(self.model.status != TicketStatus.CLOSED)
            .order_by(self.model.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_by_status(
        self,
        session: AsyncSession,
        *,
        status: TicketStatus,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[Ticket]:
        """
        Get tickets by status (oldest first by default).

        Args:
            session: Database session
            status: Ticket status
            skip: Skip number of tickets
            limit: Limit number of tickets
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of tickets with the given status
        """
        if order_by is None:
            order_by = self.model.created_at.asc()

        query = (
            select(self.model)
            .where(self.model.status == status)
            .order_by(order_by)
            .offset(skip)
            .limit(limit)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_closed(
        self,
        session: AsyncSession,
        *,
        operator_id: Optional[int] = None,
        from_at: Optional[datetime] = None,
        to_at: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[Ticket]:
        """
        Get closed tickets, optionally filtered by operator and close period.

        Args:
            session: Database session
            operator_id: Optional operator user id
            from_at: Optional lower bound for closed_at
            to_at: Optional upper bound for closed_at
            skip: Skip number of tickets
            limit: Limit number of tickets
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of closed tickets
        """
        query = select(self.model).where(self.model.status == TicketStatus.CLOSED)

        if operator_id is not None:
            query = query.where(self.model.operator_id == operator_id)

        query = self._apply_closed_period(query, from_at, to_at)

        if order_by is None:
            order_by = self.model.closed_at.desc().nullslast()

        query = query.order_by(order_by).offset(skip).limit(limit)
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def assign_operator(
        self,
        session: AsyncSession,
        *,
        id: int,
        operator_id: Optional[int],
    ) -> Optional[Ticket]:
        """
        Assign an operator to a ticket or clear the assignment.

        Only updates the link; role and status validation belong to the service
        layer. Does not commit.

        Args:
            session: Database session
            id: Ticket id
            operator_id: Operator user id or None to unassign

        Returns:
            Updated ticket or None if not found
        """
        return await self.update_field(
            session, id=id, field="operator_id", value=operator_id
        )

    @log_database_queries
    async def count_by_operator(
        self, session: AsyncSession, *, operator_id: int
    ) -> int:
        """
        Count all tickets assigned to an operator.

        Args:
            session: Database session
            operator_id: Operator user id

        Returns:
            int: Tickets count
        """
        result = await session.execute(
            select(func.count())
            .select_from(self.model)
            .where(self.model.operator_id == operator_id)
        )
        return result.scalar_one()

    @log_database_queries
    async def count_by_status(
        self, session: AsyncSession, *, status: TicketStatus
    ) -> int:
        """
        Count tickets with the given status.

        Args:
            session: Database session
            status: Ticket status

        Returns:
            int: Tickets count
        """
        result = await session.execute(
            select(func.count())
            .select_from(self.model)
            .where(self.model.status == status)
        )
        return result.scalar_one()

    @log_database_queries
    async def count_active_by_operator(
        self, session: AsyncSession, *, operator_id: int
    ) -> int:
        """
        Count not closed tickets of an operator.

        Args:
            session: Database session
            operator_id: Operator user id

        Returns:
            int: Active tickets count
        """
        result = await session.execute(
            select(func.count())
            .select_from(self.model)
            .where(self.model.operator_id == operator_id)
            .where(self.model.status != TicketStatus.CLOSED)
        )
        return result.scalar_one()

    @log_database_queries
    async def count_closed(
        self,
        session: AsyncSession,
        *,
        operator_id: Optional[int] = None,
        from_at: Optional[datetime] = None,
        to_at: Optional[datetime] = None,
    ) -> int:
        """
        Count closed tickets, optionally filtered by operator and close period.

        Args:
            session: Database session
            operator_id: Optional operator user id
            from_at: Optional lower bound for closed_at
            to_at: Optional upper bound for closed_at

        Returns:
            int: Closed tickets count
        """
        query = (
            select(func.count())
            .select_from(self.model)
            .where(self.model.status == TicketStatus.CLOSED)
        )

        if operator_id is not None:
            query = query.where(self.model.operator_id == operator_id)

        query = self._apply_closed_period(query, from_at, to_at)

        result = await session.execute(query)
        return result.scalar_one()

    # ==================== HELPERS ====================

    def _apply_closed_period(
        self,
        query: Select,
        from_at: Optional[datetime],
        to_at: Optional[datetime],
    ) -> Select:
        """
        Add closed_at bounds to the given query.

        Args:
            query: Select object (select() sqlalchemy.orm method)
            from_at: Optional lower bound for closed_at
            to_at: Optional upper bound for closed_at

        Returns:
            Updated given query with the period filters
        """
        if from_at is not None:
            query = query.where(self.model.closed_at >= from_at)
        if to_at is not None:
            query = query.where(self.model.closed_at <= to_at)
        return query
