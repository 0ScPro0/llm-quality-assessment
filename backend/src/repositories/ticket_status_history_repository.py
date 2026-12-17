"""Repository for ticket status transition history.

Repositories flush but never commit: commit/rollback is the service layer's
responsibility.
"""

from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.log import log_database_queries
from database.models.ticket_status_history import TicketStatusHistory
from enums.ticket import TicketStatus
from repositories.base_repository import BaseRepository
from schemas import CreateTicketStatusHistory, UpdateTicketStatusHistory


class TicketStatusHistoryRepository(
    BaseRepository[
        TicketStatusHistory, CreateTicketStatusHistory, UpdateTicketStatusHistory
    ]
):
    """CRUD repository for ticket status history (no commit; caller owns transactions)."""

    @log_database_queries
    async def get_by_ticket(
        self,
        session: AsyncSession,
        *,
        ticket_id: int,
        skip: int = 0,
        limit: int = 100,
        ascending: bool = True,
        relationships: Optional[List[str]] = None,
    ) -> List[TicketStatusHistory]:
        """
        Get status transitions of a ticket in chronological order.

        Args:
            session: Database session
            ticket_id: Ticket id
            skip: Skip number of records
            limit: Limit number of records
            ascending: True for oldest first, False for newest first
            relationships: List of relationship names to load

        Returns:
            List of status transitions
        """
        query = select(self.model).where(self.model.ticket_id == ticket_id)

        if ascending:
            query = query.order_by(self.model.created_at.asc(), self.model.id.asc())
        else:
            query = query.order_by(self.model.created_at.desc(), self.model.id.desc())

        query = query.offset(skip).limit(limit)
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_last_by_ticket(
        self,
        session: AsyncSession,
        *,
        ticket_id: int,
        relationships: Optional[List[str]] = None,
    ) -> Optional[TicketStatusHistory]:
        """
        Get the latest status transition of a ticket.

        Args:
            session: Database session
            ticket_id: Ticket id
            relationships: List of relationship names to load

        Returns:
            Latest transition or None if not found
        """
        query = (
            select(self.model)
            .where(self.model.ticket_id == ticket_id)
            .order_by(self.model.created_at.desc(), self.model.id.desc())
            .limit(1)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return result.scalar_one_or_none()

    @log_database_queries
    async def get_first_by_ticket_and_status(
        self,
        session: AsyncSession,
        *,
        ticket_id: int,
        status: TicketStatus,
        relationships: Optional[List[str]] = None,
    ) -> Optional[TicketStatusHistory]:
        """
        Get the first transition of a ticket into the given status.

        Useful for objective timestamps such as the moment a ticket was
        accepted or closed.

        Args:
            session: Database session
            ticket_id: Ticket id
            status: New ticket status
            relationships: List of relationship names to load

        Returns:
            First matching transition or None if not found
        """
        query = (
            select(self.model)
            .where(self.model.ticket_id == ticket_id)
            .where(self.model.new_status == status)
            .order_by(self.model.created_at.asc(), self.model.id.asc())
            .limit(1)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return result.scalar_one_or_none()

    @log_database_queries
    async def count_by_ticket(self, session: AsyncSession, *, ticket_id: int) -> int:
        """
        Count status transitions of a ticket.

        Args:
            session: Database session
            ticket_id: Ticket id

        Returns:
            int: Transitions count
        """
        result = await session.execute(
            select(func.count())
            .select_from(self.model)
            .where(self.model.ticket_id == ticket_id)
        )
        return result.scalar_one()
