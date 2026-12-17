"""Pydantic schemas for authentication and current-user responses."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from enums import UserRole


class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    access_token_expires_in: int


class RefreshToken(BaseModel):
    refresh_token: str
    refresh_token_expires_in: int


class Token(AccessToken, RefreshToken):
    pass


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr = Field(..., max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    # Public registration creates clients only by default.
    role: UserRole = Field(default=UserRole.CLIENT)


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class UserRead(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    user: UserRead
    token: Token


class MessageResponse(BaseModel):
    detail: str
