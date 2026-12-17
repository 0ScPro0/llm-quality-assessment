from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from enums import TicketStatus


class BaseTicketStatusHistory(BaseModel):
    old_status: Optional[TicketStatus] = None
    new_status: TicketStatus = Field(...)

    model_config = ConfigDict(from_attributes=True)


class CreateTicketStatusHistory(BaseTicketStatusHistory):
    ticket_id: int = Field(..., gt=0)
    changed_by: Optional[int] = Field(None, gt=0)


class UpdateTicketStatusHistory(BaseModel):
    old_status: Optional[TicketStatus] = None
    new_status: Optional[TicketStatus] = None
    changed_by: Optional[int] = Field(None, gt=0)

    model_config = ConfigDict(from_attributes=True)
