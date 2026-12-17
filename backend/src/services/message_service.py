"""Chat/message business logic."""

from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import BadRequestError
from database.models.ticket import Ticket
from database.models.user import User
from repositories import message_repository
from services.ticket_service import ensure_can_post_message


async def list_messages(
    session: AsyncSession,
    *,
    ticket: Ticket,
    user: User,
    skip: int = 0,
    limit: int = 100,
) -> list:
    # Access check is done by caller (ensure_ticket_access) but keep safe default.
    from services.ticket_service import ensure_ticket_access

    ensure_ticket_access(ticket, user)
    return await message_repository.get_by_ticket(
        session,
        ticket_id=ticket.id,
        skip=skip,
        limit=limit,
        ascending=True,
    )


async def create_message(
    session: AsyncSession,
    *,
    ticket: Ticket,
    sender: User,
    content: str,
):
    ensure_can_post_message(ticket, sender)
    clean = content.strip()
    if not clean:
        raise BadRequestError("Message content cannot be empty")

    message = await message_repository.create(
        session,
        object_in={
            "ticket_id": ticket.id,
            "sender_id": sender.id,
            "content": clean,
        },
    )
    await session.commit()
    await session.refresh(message)
    return message
