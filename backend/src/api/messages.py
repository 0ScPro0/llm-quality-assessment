"""Message endpoints for ticket chat."""

from fastapi import APIRouter, Query, status

from api.deps import CurrentUser, MessageServiceDep, TicketServiceDep
from schemas.message_schemas import MessageCreateRequest, MessageRead
from services.ws_manager import manager

router = APIRouter(prefix="/tickets/{ticket_id}/messages", tags=["messages"])


@router.get("", response_model=list[MessageRead])
async def list_messages(
    ticket_id: int,
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
    message_service: MessageServiceDep,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
) -> list[MessageRead]:
    ticket = await ticket_service.get_ticket_or_404(ticket_id)
    ticket_service.ensure_ticket_access(ticket, current_user)
    messages = await message_service.list_messages(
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
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
    message_service: MessageServiceDep,
) -> MessageRead:
    ticket = await ticket_service.get_ticket_or_404(ticket_id)
    # ensure_ticket_access is enforced inside create_message via ensure_can_post_message too,
    # but call explicitly for clearer errors on non-participants.
    ticket_service.ensure_ticket_access(ticket, current_user)
    message = await message_service.create_message(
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
