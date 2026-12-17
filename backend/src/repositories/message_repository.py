"""Repository for chat messages and ticket conversation history.

Repositories flush but never commit: commit/rollback is the service layer's
responsibility.
"""

from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.log import log_database_queries
from database.models.message import Message
from repositories.base_repository import BaseRepository
from schemas import CreateMessage, UpdateMessage


class MessageRepository(BaseRepository[Message, CreateMessage, UpdateMessage]):
    """CRUD repository for messages (no commit; caller owns transactions)."""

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
    ) -> List[Message]:
        """
        Get ticket messages in chronological order.

        Args:
            session: Database session
            ticket_id: Ticket id
            skip: Skip number of messages
            limit: Limit number of messages
            ascending: True for oldest first, False for newest first
            relationships: List of relationship names to load

        Returns:
            List of ticket messages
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
    ) -> Optional[Message]:
        """
        Get the latest message of a ticket.

        Args:
            session: Database session
            ticket_id: Ticket id
            relationships: List of relationship names to load

        Returns:
            Latest message or None if the ticket has no messages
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
    async def get_first_by_ticket_and_sender(
        self,
        session: AsyncSession,
        *,
        ticket_id: int,
        sender_id: int,
        relationships: Optional[List[str]] = None,
    ) -> Optional[Message]:
        """
        Get the first message of a ticket written by the given sender.

        Args:
            session: Database session
            ticket_id: Ticket id
            sender_id: Sender user id
            relationships: List of relationship names to load

        Returns:
            First sender message or None if not found
        """
        query = (
            select(self.model)
            .where(self.model.ticket_id == ticket_id)
            .where(self.model.sender_id == sender_id)
            .order_by(self.model.created_at.asc(), self.model.id.asc())
            .limit(1)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return result.scalar_one_or_none()

    @log_database_queries
    async def count_by_ticket(self, session: AsyncSession, *, ticket_id: int) -> int:
        """
        Count messages of a ticket.

        Args:
            session: Database session
            ticket_id: Ticket id

        Returns:
            int: Messages count
        """
        result = await session.execute(
            select(func.count())
            .select_from(self.model)
            .where(self.model.ticket_id == ticket_id)
        )
        return result.scalar_one()
