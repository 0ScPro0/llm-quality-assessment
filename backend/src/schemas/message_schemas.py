"""Request/response schemas for chat messages."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# --- API schemas ---

class MessageCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)


class MessageRead(BaseModel):
    id: int
    ticket_id: int
    sender_id: int
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Internal/CRUD schemas (kept for repository compatibility) ---

class BaseMessage(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)

    model_config = ConfigDict(from_attributes=True)


class CreateMessage(BaseMessage):
    ticket_id: int = Field(..., gt=0)
    sender_id: int = Field(..., gt=0)


class UpdateMessage(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=10000)

    model_config = ConfigDict(from_attributes=True)
