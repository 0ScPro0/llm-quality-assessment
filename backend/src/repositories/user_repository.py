"""Repository for user records and user-specific lookups.

Repositories flush but never commit: commit/rollback is the service layer's
responsibility.
"""

from typing import Any, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.log import log_database_queries
from database.models.user import User
from enums import UserRole
from repositories.base_repository import BaseRepository
from schemas import CreateUser, UpdateUser


class UserRepository(BaseRepository[User, CreateUser, UpdateUser]):
    """CRUD repository for users (no commit; caller owns transactions)."""

    @log_database_queries
    async def get_by_email(
        self,
        session: AsyncSession,
        *,
        email: str,
        relationships: Optional[List[str]] = None,
    ) -> Optional[User]:
        """
        Get user by email.

        Args:
            session: Database session
            email: User email
            relationships: List of relationship names to load

        Returns:
            User or None if not found
        """
        query = select(self.model).where(self.model.email == email)
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return result.scalar_one_or_none()

    @log_database_queries
    async def get_by_role(
        self,
        session: AsyncSession,
        *,
        role: UserRole,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[User]:
        """
        Get users by role with pagination.

        Args:
            session: Database session
            role: User role
            skip: Skip number of users
            limit: Limit number of users
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of users
        """
        if order_by is None:
            order_by = self.model.id

        query = (
            select(self.model)
            .where(self.model.role == role)
            .order_by(order_by)
            .offset(skip)
            .limit(limit)
        )
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_operators(
        self,
        session: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[User]:
        """
        Get users with the operator role.

        Args:
            session: Database session
            skip: Skip number of users
            limit: Limit number of users
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of operators
        """
        return await self.get_by_role(
            session,
            role=UserRole.OPERATOR,
            skip=skip,
            limit=limit,
            order_by=order_by,
            relationships=relationships,
        )

    @log_database_queries
    async def is_email_taken(self, session: AsyncSession, *, email: str) -> bool:
        """
        Check whether a user with the given email exists.

        Args:
            session: Database session
            email: User email

        Returns:
            bool: True if email is already used, False otherwise
        """
        result = await session.execute(
            select(self.model.id).where(self.model.email == email).limit(1)
        )
        return result.scalar_one_or_none() is not None

    @log_database_queries
    async def count_by_role(self, session: AsyncSession, *, role: UserRole) -> int:
        """
        Count users with the given role.

        Args:
            session: Database session
            role: User role

        Returns:
            int: Users count
        """
        result = await session.execute(
            select(func.count()).select_from(self.model).where(self.model.role == role)
        )
        return result.scalar_one()
