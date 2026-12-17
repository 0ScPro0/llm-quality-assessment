"""Authentication service."""

from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.exceptions import BadRequestError, ConflictError, UnauthorizedError
from core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from database.models.user import User
from enums import UserRole
from repositories import user_repository


class AuthService:
    """Business logic for registration and authentication."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def register_user(
        self,
        *,
        name: str,
        email: str,
        password: str,
        role: UserRole,
    ) -> User:
        existing = await user_repository.get_by_email(self.session, email=email)
        if existing:
            raise ConflictError("User with this email already exists")

        # Safety: public registration cannot create admins/operators.
        if role not in {UserRole.CLIENT}:
            raise BadRequestError("Only client registration is allowed")

        user = await user_repository.create(
            self.session,
            object_in={
                "name": name.strip(),
                "email": email.lower().strip(),
                "password_hash": hash_password(password),
                "role": role,
            },
        )
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def authenticate_user(self, *, email: str, password: str) -> User:
        user = await user_repository.get_by_email(self.session, email=email.lower().strip())
        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password")
        return user

    def issue_tokens(self, user: User) -> dict:
        access_expires = timedelta(minutes=settings.security.access_token_expire_minutes)
        refresh_expires = timedelta(days=settings.security.refresh_token_expire_days)
        access = create_access_token({"sub": str(user.id)}, expires_delta=access_expires)
        refresh = create_refresh_token({"sub": str(user.id)}, expires_delta=refresh_expires)
        return {
            "access_token": access,
            "token_type": "bearer",
            "access_token_expires_in": int(access_expires.total_seconds()),
            "refresh_token": refresh,
            "refresh_token_expires_in": int(refresh_expires.total_seconds()),
        }
