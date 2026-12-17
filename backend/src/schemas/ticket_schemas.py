"""Request/response schemas for tickets and status history."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from enums import TicketStatus


# --- API request schemas ---

class TicketCreateRequest(BaseModel):
    subject: str = Field(..., min_length=1, max_length=255)
    # Initial client message / problem description.
    description: str = Field(..., min_length=1, max_length=10000)


class TicketStatusUpdateRequest(BaseModel):
    status: TicketStatus


# --- API response schemas ---

class TicketRead(BaseModel):
    id: int
    client_id: int
    operator_id: Optional[int] = None
    subject: str
    status: TicketStatus
    created_at: datetime
    closed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class TicketDetail(TicketRead):
    # Convenience field for UI; sourced from the first message when available.
    description: Optional[str] = None


class TicketStatusHistoryRead(BaseModel):
    id: int
    ticket_id: int
    old_status: Optional[TicketStatus] = None
    new_status: TicketStatus
    changed_by: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Internal/CRUD schemas (kept for repository compatibility) ---

class BaseTicket(BaseModel):
    subject: str = Field(..., max_length=255)
    status: TicketStatus = Field(TicketStatus.NEW)

    model_config = ConfigDict(from_attributes=True)


class CreateTicket(BaseTicket):
    client_id: int = Field(..., gt=0)
    operator_id: Optional[int] = Field(None, gt=0)


class UpdateTicket(BaseModel):
    subject: Optional[str] = Field(None, max_length=255)
    status: Optional[TicketStatus] = None
    client_id: Optional[int] = Field(None, gt=0)
    operator_id: Optional[int] = Field(None, gt=0)
    closed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
