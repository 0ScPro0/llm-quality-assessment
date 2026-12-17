"""Unit tests for ticket service business rules (no DB)."""

from datetime import datetime, timezone

import pytest

from core.exceptions import BadRequestError, ForbiddenError
from enums import TicketStatus, UserRole
from services.ticket_service import (
    _validate_transition,
    ensure_can_post_message,
    ensure_ticket_access,
)


class Dummy:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)


def make_user(user_id: int, role: UserRole):
    return Dummy(id=user_id, role=role)


def make_ticket(*, ticket_id=1, client_id=10, operator_id=None, status=TicketStatus.NEW):
    return Dummy(
        id=ticket_id,
        client_id=client_id,
        operator_id=operator_id,
        status=status,
        subject="Test",
        created_at=datetime.now(timezone.utc),
        closed_at=None,
    )


@pytest.mark.unit
def test_client_can_access_only_own_ticket():
    client = make_user(10, UserRole.CLIENT)
    own = make_ticket(client_id=10)
    other = make_ticket(client_id=11)

    ensure_ticket_access(own, client)
    with pytest.raises(ForbiddenError):
        ensure_ticket_access(other, client)


@pytest.mark.unit
def test_operator_can_access_queue_ticket_or_assigned_ticket():
    operator = make_user(20, UserRole.OPERATOR)
    queue_ticket = make_ticket(status=TicketStatus.NEW, operator_id=None)
    assigned = make_ticket(status=TicketStatus.IN_PROGRESS, operator_id=20)
    foreign = make_ticket(status=TicketStatus.IN_PROGRESS, operator_id=21)

    ensure_ticket_access(queue_ticket, operator)
    ensure_ticket_access(assigned, operator)
    with pytest.raises(ForbiddenError):
        ensure_ticket_access(foreign, operator)


@pytest.mark.unit
def test_operator_cannot_post_before_accept():
    operator = make_user(20, UserRole.OPERATOR)
    queue_ticket = make_ticket(status=TicketStatus.NEW, operator_id=None)

    with pytest.raises(ForbiddenError):
        ensure_can_post_message(queue_ticket, operator)


@pytest.mark.unit
def test_cannot_post_to_closed_ticket():
    client = make_user(10, UserRole.CLIENT)
    ticket = make_ticket(client_id=10, operator_id=20, status=TicketStatus.CLOSED)

    with pytest.raises(BadRequestError):
        ensure_can_post_message(ticket, client)


@pytest.mark.unit
def test_client_cannot_set_operator_status():
    client = make_user(10, UserRole.CLIENT)
    ticket = make_ticket(client_id=10, status=TicketStatus.ACCEPTED)

    with pytest.raises(ForbiddenError):
        _validate_transition(ticket, client, TicketStatus.IN_PROGRESS)


@pytest.mark.unit
def test_client_can_close_only_resolved_ticket():
    client = make_user(10, UserRole.CLIENT)
    resolved = make_ticket(client_id=10, status=TicketStatus.RESOLVED)
    in_progress = make_ticket(client_id=10, status=TicketStatus.IN_PROGRESS)

    _validate_transition(resolved, client, TicketStatus.CLOSED)
    with pytest.raises(BadRequestError):
        _validate_transition(in_progress, client, TicketStatus.CLOSED)


@pytest.mark.unit
def test_invalid_transition_rejected():
    operator = make_user(20, UserRole.OPERATOR)
    ticket = make_ticket(client_id=10, operator_id=20, status=TicketStatus.NEW)

    with pytest.raises(BadRequestError):
        _validate_transition(ticket, operator, TicketStatus.RESOLVED)
