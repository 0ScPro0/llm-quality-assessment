"""Chat/message business logic."""

from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import BadRequestError
from database.models.ticket import Ticket
from database.models.user import User
from repositories import message_repository
from services.ticket_service import TicketService


class MessageService:
    """Business logic for ticket chat messages."""

    def __init__(self, session: AsyncSession, ticket_service: TicketService | None = None):
        self.session = session
        self.ticket_service = ticket_service or TicketService(session)

    async def list_messages(
        self,
        *,
        ticket: Ticket,
        user: User,
        skip: int = 0,
        limit: int = 100,
    ) -> list:
        self.ticket_service.ensure_ticket_access(ticket, user)
        return await message_repository.get_by_ticket(
            self.session,
            ticket_id=ticket.id,
            skip=skip,
            limit=limit,
            ascending=True,
        )

    async def create_message(
        self,
        *,
        ticket: Ticket,
        sender: User,
        content: str,
    ):
        self.ticket_service.ensure_can_post_message(ticket, sender)
        clean = content.strip()
        if not clean:
            raise BadRequestError("Message content cannot be empty")

        message = await message_repository.create(
            self.session,
            object_in={
                "ticket_id": ticket.id,
                "sender_id": sender.id,
                "content": clean,
            },
        )
        await self.session.commit()
        await self.session.refresh(message)
        return message
