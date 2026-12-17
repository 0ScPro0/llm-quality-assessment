from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from enums import UserRole


class BaseUser(BaseModel):
    name: str = Field(..., max_length=255)
    email: EmailStr = Field(..., max_length=255)
    role: UserRole = Field(UserRole.CLIENT)

    model_config = ConfigDict(from_attributes=True)


class CreateUser(BaseUser):
    password_hash: str = Field(
        ...,
        min_length=8,
        max_length=255,
    )


class UpdateUser(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    email: Optional[EmailStr] = Field(None, max_length=255)
    role: Optional[UserRole] = None
    password_hash: Optional[str] = Field(None, min_length=8, max_length=255)
    refresh_token: Optional[str] = Field(None, max_length=512)
    refresh_token_expires_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
