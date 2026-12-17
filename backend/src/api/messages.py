"""Message endpoints for ticket chat."""

from fastapi import APIRouter, Query, status

from api.deps import CurrentUser, DbSession
from schemas.message_schemas import MessageCreateRequest, MessageRead
from services import message_service, ticket_service
from services.ws_manager import manager

router = APIRouter(prefix="/tickets/{ticket_id}/messages", tags=["messages"])


@router.get("", response_model=list[MessageRead])
async def list_messages(
    ticket_id: int,
    session: DbSession,
    current_user: CurrentUser,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
) -> list[MessageRead]:
    ticket = await ticket_service.get_ticket_or_404(session, ticket_id)
    ticket_service.ensure_ticket_access(ticket, current_user)
    messages = await message_service.list_messages(
        session,
        ticket=ticket,
        user=current_user,
        skip=skip,
        limit=limit,
    )
    return [MessageRead.model_validate(m) for m in messages]


@router.post("", response_model=MessageRead, status_code=status.HTTP_201_CREATED)
async def create_message(
    ticket_id: int,
    payload: MessageCreateRequest,
    session: DbSession,
    current_user: CurrentUser,
) -> MessageRead:
    ticket = await ticket_service.get_ticket_or_404(session, ticket_id)
    # ensure_ticket_access is enforced inside create_message via ensure_can_post_message too,
    # but call explicitly for clearer errors on non-participants.
    ticket_service.ensure_ticket_access(ticket, current_user)
    message = await message_service.create_message(
        session,
        ticket=ticket,
        sender=current_user,
        content=payload.content,
    )

    # Real-time push to connected clients/operators in this ticket room.
    await manager.broadcast(
        ticket_id,
        {
            "type": "message.created",
            "data": MessageRead.model_validate(message).model_dump(mode="json"),
        },
    )
    return MessageRead.model_validate(message)
