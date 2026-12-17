"""Ticket endpoints (client/operator/admin)."""

from typing import Optional

from fastapi import APIRouter, Query, status

from api.deps import CurrentUser, DbSession, TicketServiceDep
from enums import TicketStatus
from schemas.ticket_schemas import (
    TicketCreateRequest,
    TicketDetail,
    TicketRead,
    TicketStatusHistoryRead,
    TicketStatusUpdateRequest,
)
from repositories import ticket_status_history_repository

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    payload: TicketCreateRequest,
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
) -> TicketRead:
    # Only clients create tickets in the normal flow; admins could be allowed later if needed.
    if current_user.role.value != "client":
        # Keep message explicit; avoids accidental operator/admin-created client tickets.
        from core.exceptions import ForbiddenError

        raise ForbiddenError("Only clients can create tickets")
    ticket = await ticket_service.create_ticket(
        client=current_user,
        subject=payload.subject,
        description=payload.description,
    )
    return TicketRead.model_validate(ticket)


@router.get("", response_model=list[TicketRead])
async def list_tickets(
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
    status_filter: Optional[TicketStatus] = Query(default=None, alias="status"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
) -> list[TicketRead]:
    tickets = await ticket_service.list_tickets(
        user=current_user,
        status=status_filter,
        skip=skip,
        limit=limit,
    )
    return [TicketRead.model_validate(t) for t in tickets]


@router.get("/{ticket_id}", response_model=TicketDetail)
async def get_ticket(
    ticket_id: int,
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
) -> TicketDetail:
    ticket = await ticket_service.get_ticket_or_404(ticket_id)
    ticket_service.ensure_ticket_access(ticket, current_user)
    data = await ticket_service.get_ticket_detail(ticket=ticket)
    return TicketDetail.model_validate(data)


@router.post("/{ticket_id}/accept", response_model=TicketRead)
async def accept_ticket(
    ticket_id: int,
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
) -> TicketRead:
    ticket = await ticket_service.get_ticket_or_404(ticket_id)
    ticket_service.ensure_ticket_access(ticket, current_user)
    ticket = await ticket_service.accept_ticket(ticket=ticket, operator=current_user)
    return TicketRead.model_validate(ticket)


@router.patch("/{ticket_id}/status", response_model=TicketRead)
async def change_ticket_status(
    ticket_id: int,
    payload: TicketStatusUpdateRequest,
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
) -> TicketRead:
    ticket = await ticket_service.get_ticket_or_404(ticket_id)
    ticket_service.ensure_ticket_access(ticket, current_user)
    ticket = await ticket_service.change_status(
        ticket=ticket,
        user=current_user,
        new_status=payload.status,
    )
    return TicketRead.model_validate(ticket)


@router.post("/{ticket_id}/close", response_model=TicketRead)
async def close_ticket(
    ticket_id: int,
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
) -> TicketRead:
    """Convenience endpoint: RESOLVED -> CLOSED (or admin override via status rules)."""
    ticket = await ticket_service.get_ticket_or_404(ticket_id)
    ticket_service.ensure_ticket_access(ticket, current_user)
    ticket = await ticket_service.change_status(
        ticket=ticket,
        user=current_user,
        new_status=TicketStatus.CLOSED,
    )
    return TicketRead.model_validate(ticket)


@router.get("/{ticket_id}/history", response_model=list[TicketStatusHistoryRead])
async def get_ticket_history(
    ticket_id: int,
    session: DbSession,
    current_user: CurrentUser,
    ticket_service: TicketServiceDep,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
) -> list[TicketStatusHistoryRead]:
    ticket = await ticket_service.get_ticket_or_404(ticket_id)
    ticket_service.ensure_ticket_access(ticket, current_user)
    history = await ticket_status_history_repository.get_by_ticket(
        session, ticket_id=ticket.id, skip=skip, limit=limit, ascending=True
    )
    return [TicketStatusHistoryRead.model_validate(item) for item in history]
