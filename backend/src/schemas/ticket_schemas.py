from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from enums import TicketStatus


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
