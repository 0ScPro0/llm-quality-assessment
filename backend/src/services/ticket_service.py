"""Ticket business logic: access control, status transitions, and chat rules."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from database.models.ticket import Ticket
from database.models.user import User
from enums import TicketStatus, UserRole
from repositories import (
    message_repository,
    ticket_repository,
    ticket_status_history_repository,
)
from schemas.ticket_status_history_schemas import CreateTicketStatusHistory

# Allowed status transitions. Admin can also use the same map; keep logic explicit.
ALLOWED_TRANSITIONS: dict[TicketStatus, set[TicketStatus]] = {
    TicketStatus.NEW: {TicketStatus.ACCEPTED},
    TicketStatus.ACCEPTED: {
        TicketStatus.IN_PROGRESS,
        TicketStatus.WAITING_CLIENT,
        TicketStatus.RESOLVED,
    },
    TicketStatus.IN_PROGRESS: {
        TicketStatus.WAITING_CLIENT,
        TicketStatus.RESOLVED,
    },
    TicketStatus.WAITING_CLIENT: {
        TicketStatus.IN_PROGRESS,
        TicketStatus.RESOLVED,
    },
    TicketStatus.RESOLVED: {TicketStatus.CLOSED, TicketStatus.IN_PROGRESS},
    TicketStatus.CLOSED: {TicketStatus.REOPENED},
    TicketStatus.REOPENED: {TicketStatus.IN_PROGRESS, TicketStatus.ACCEPTED},
}


class TicketService:
    """Business logic for ticket lifecycle and access control."""

    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _is_admin(user: User) -> bool:
        return user.role == UserRole.ADMIN

    @staticmethod
    def _is_operator(user: User) -> bool:
        return user.role == UserRole.OPERATOR

    @staticmethod
    def _is_client(user: User) -> bool:
        return user.role == UserRole.CLIENT

    def ensure_ticket_access(self, ticket: Ticket, user: User) -> None:
        """Raise if the user is not allowed to view/mutate the ticket."""
        if self._is_admin(user):
            return
        if self._is_client(user):
            if ticket.client_id != user.id:
                raise ForbiddenError("You do not have access to this ticket")
            return
        if self._is_operator(user):
            # Operators can see unassigned NEW tickets (queue) or tickets assigned to them.
            if ticket.operator_id == user.id:
                return
            if ticket.status == TicketStatus.NEW and ticket.operator_id is None:
                return
            raise ForbiddenError("You do not have access to this ticket")
        raise ForbiddenError("You do not have access to this ticket")

    def ensure_can_post_message(self, ticket: Ticket, user: User) -> None:
        """Validate that the user can post a chat message to the ticket."""
        self.ensure_ticket_access(ticket, user)

        if ticket.status == TicketStatus.CLOSED:
            raise BadRequestError("Cannot send messages to a closed ticket")

        if self._is_client(user):
            # Client can message only their own ticket and only after it is not NEW? allow anytime before close.
            if ticket.client_id != user.id:
                raise ForbiddenError("You do not have access to this ticket")
            return

        if self._is_operator(user):
            if ticket.operator_id != user.id:
                raise ForbiddenError("Operator must accept the ticket before messaging")
            return

        if self._is_admin(user):
            # Admins are not chat participants in this MVP.
            raise ForbiddenError("Admins cannot post chat messages")

    async def get_ticket_or_404(self, ticket_id: int) -> Ticket:
        ticket = await ticket_repository.get(self.session, ticket_id)
        if ticket is None:
            raise NotFoundError("Ticket not found")
        return ticket

    async def create_ticket(self, *, client: User, subject: str, description: str) -> Ticket:
        """Create a ticket and persist the initial client message."""
        ticket = await ticket_repository.create(
            self.session,
            object_in={
                "client_id": client.id,
                "operator_id": None,
                "subject": subject,
                "status": TicketStatus.NEW,
            },
        )
        # Record initial status for audit/history.
        await ticket_status_history_repository.create(
            self.session,
            object_in=CreateTicketStatusHistory(
                ticket_id=ticket.id,
                old_status=None,
                new_status=TicketStatus.NEW,
                changed_by=client.id,
            ),
        )
        # Store the initial problem description as the first chat message.
        await message_repository.create(
            self.session,
            object_in={
                "ticket_id": ticket.id,
                "sender_id": client.id,
                "content": description,
            },
        )
        await self.session.commit()
        await self.session.refresh(ticket)
        return ticket

    async def list_tickets(
        self,
        *,
        user: User,
        status: Optional[TicketStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Ticket]:
        if self._is_admin(user):
            if status is not None:
                return await ticket_repository.get_by_status(
                    self.session, status=status, skip=skip, limit=limit
                )
            return await ticket_repository.get_many(
                self.session, skip=skip, limit=limit, order_by=Ticket.created_at.desc()
            )

        if self._is_client(user):
            return await ticket_repository.get_by_client(
                self.session, client_id=user.id, status=status, skip=skip, limit=limit
            )

        if self._is_operator(user):
            # For operators: show their assigned tickets; if status=NEW requested, show queue.
            if status == TicketStatus.NEW:
                return await ticket_repository.get_queue(self.session, skip=skip, limit=limit)
            return await ticket_repository.get_by_operator(
                self.session, operator_id=user.id, status=status, skip=skip, limit=limit
            )

        raise ForbiddenError("Insufficient permissions")

    async def accept_ticket(self, *, ticket: Ticket, operator: User) -> Ticket:
        """Assign ticket to operator and move NEW -> ACCEPTED atomically."""
        if not self._is_operator(operator) and not self._is_admin(operator):
            raise ForbiddenError("Only operators can accept tickets")

        if ticket.status != TicketStatus.NEW or ticket.operator_id is not None:
            raise BadRequestError("Ticket is not available for acceptance")

        old_status = ticket.status
        ticket.operator_id = operator.id
        ticket.status = TicketStatus.ACCEPTED
        self.session.add(ticket)
        await self.session.flush()

        await ticket_status_history_repository.create(
            self.session,
            object_in=CreateTicketStatusHistory(
                ticket_id=ticket.id,
                old_status=old_status,
                new_status=TicketStatus.ACCEPTED,
                changed_by=operator.id,
            ),
        )
        await self.session.commit()
        await self.session.refresh(ticket)
        return ticket

    def _validate_transition(self, ticket: Ticket, user: User, new_status: TicketStatus) -> None:
        if new_status == ticket.status:
            raise BadRequestError("Ticket already has this status")

        allowed = ALLOWED_TRANSITIONS.get(ticket.status, set())
        if new_status not in allowed:
            raise BadRequestError(
                f"Transition from {ticket.status.value} to {new_status.value} is not allowed"
            )

        if self._is_client(user):
            # Clients may only close/reopen their own tickets in limited cases.
            if new_status not in {TicketStatus.CLOSED, TicketStatus.REOPENED}:
                raise ForbiddenError("Clients cannot set this status")
            if ticket.client_id != user.id:
                raise ForbiddenError("You do not have access to this ticket")
            # Client can confirm resolution by closing a resolved ticket, or reopen a closed one.
            if new_status == TicketStatus.CLOSED and ticket.status != TicketStatus.RESOLVED:
                raise BadRequestError("Client can close only a resolved ticket")
            if new_status == TicketStatus.REOPENED and ticket.status != TicketStatus.CLOSED:
                raise BadRequestError("Only closed tickets can be reopened")
            return

        if self._is_operator(user):
            if ticket.operator_id != user.id:
                raise ForbiddenError("Operator is not assigned to this ticket")
            # Operators should not close directly unless it came through allowed transition (RESOLVED->CLOSED allowed).
            return

        if self._is_admin(user):
            return

        raise ForbiddenError("Insufficient permissions")

    async def change_status(self, *, ticket: Ticket, user: User, new_status: TicketStatus) -> Ticket:
        self._validate_transition(ticket, user, new_status)

        old_status = ticket.status
        ticket.status = new_status
        now = datetime.now(timezone.utc)
        if new_status == TicketStatus.CLOSED:
            ticket.closed_at = now
        elif new_status == TicketStatus.REOPENED:
            ticket.closed_at = None
        self.session.add(ticket)
        await self.session.flush()

        await ticket_status_history_repository.create(
            self.session,
            object_in=CreateTicketStatusHistory(
                ticket_id=ticket.id,
                old_status=old_status,
                new_status=new_status,
                changed_by=user.id,
            ),
        )
        await self.session.commit()
        await self.session.refresh(ticket)
        return ticket

    async def get_ticket_detail(self, *, ticket: Ticket) -> dict:
        """Return ticket data with the initial description (first message) for convenience."""
        first_message = await message_repository.get_by_ticket(
            self.session, ticket_id=ticket.id, skip=0, limit=1, ascending=True
        )
        description = first_message[0].content if first_message else None
        return {
            "id": ticket.id,
            "client_id": ticket.client_id,
            "operator_id": ticket.operator_id,
            "subject": ticket.subject,
            "status": ticket.status,
            "created_at": ticket.created_at,
            "closed_at": ticket.closed_at,
            "description": description,
        }
