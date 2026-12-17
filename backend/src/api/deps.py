"""FastAPI dependencies for DB sessions and role-based access."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import ForbiddenError
from core.security import get_current_user
from database.database import database
from database.models.user import User
from enums import UserRole


async def get_db() -> AsyncSession:
    async for session in database.get_session():
        yield session


DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: UserRole):
    async def _dependency(current_user: CurrentUser) -> User:
        if current_user.role not in roles:
            raise ForbiddenError("Insufficient permissions")
        return current_user

    return _dependency


ClientUser = Annotated[User, Depends(require_roles(UserRole.CLIENT))]
OperatorUser = Annotated[User, Depends(require_roles(UserRole.OPERATOR))]
AdminUser = Annotated[User, Depends(require_roles(UserRole.ADMIN))]
StaffUser = Annotated[User, Depends(require_roles(UserRole.OPERATOR, UserRole.ADMIN))]
