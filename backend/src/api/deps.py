"""FastAPI dependencies for DB sessions, auth, and services."""

from typing import Union, Annotated, Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import ForbiddenError
from core.security import get_current_user
from database.database import database
from database.models.user import User
from enums import UserRole
from services.auth_service import AuthService
from services.message_service import MessageService
from services.ticket_service import TicketService


async def get_db() -> Union[AsyncSession, Any]:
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


def get_auth_service(session: DbSession) -> AuthService:
    return AuthService(session)


def get_ticket_service(session: DbSession) -> TicketService:
    return TicketService(session)


def get_message_service(
    session: DbSession,
    ticket_service: "TicketServiceDep",
) -> MessageService:
    return MessageService(session, ticket_service=ticket_service)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
TicketServiceDep = Annotated[TicketService, Depends(get_ticket_service)]
MessageServiceDep = Annotated[MessageService, Depends(get_message_service)]
