from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class BaseMessage(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)

    model_config = ConfigDict(from_attributes=True)


class CreateMessage(BaseMessage):
    ticket_id: int = Field(..., gt=0)
    sender_id: int = Field(..., gt=0)


class UpdateMessage(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=10000)

    model_config = ConfigDict(from_attributes=True)
