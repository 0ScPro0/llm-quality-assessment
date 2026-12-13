"""Generic CRUD repository shared by all model repositories.

Repositories flush but never commit: commit/rollback is the service layer's
responsibility (README 10.7).
"""

from typing import Any, Dict, Generic, List, Optional, Set, Type, TypeVar, Union
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, Select
from sqlalchemy.orm import selectinload
from sqlalchemy.sql.expression import func

from database.models.base import Base
from core.log import log_database_queries

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Base class for CRUD operations (no commit; caller owns transactions)."""

    def __init__(self, model: Type[ModelType]):
        """Bind the repository to an ORM model and set protected fields."""
        # Fields that must never be changed through the update helpers.
        self._protected_fields: Set[str] = {
            "id",
            "created_at",
            "updated_at",
            "deleted_at",
        }
        self.model = model

    # ==================== GET ====================

    @log_database_queries
    async def get(
        self, session: AsyncSession, id: int, relationships: Optional[List[str]] = None
    ) -> Optional[ModelType]:
        """
        Get object by id

        Args:
            session: Database session
            id: Object id
            relationships: List of relationship names to load

        Returns:
            Object or None if not found
        """
        query = select(self.model).where(self.model.id == id)

        # Loading related objects
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return result.scalar_one_or_none()

    @log_database_queries
    async def get_many(
        self,
        session: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[ModelType]:
        """
        Get object list with pagination

        Args:
            session: Database session
            skip: Skip number of objects
            limit: Limit number of objects
            order_by: Order by field
            relationships: List of relationship names to load

        Returns:
            List of objects
        """
        query = select(self.model).offset(skip).limit(limit)

        if order_by is not None:
            query = query.order_by(order_by)

        # Loading related objects
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_by_field(
        self,
        session: AsyncSession,
        *,
        field: str,
        value: Any,
        relationships: Optional[List[str]] = None,
    ) -> Optional[ModelType]:
        """
        Get object by field value (email, username etc.)

        Args:
            session: Database session
            field: Field name
            value: Field value
            relationships: List of relationship names to load

        Returns:
            Object or None if not found
        """
        if not hasattr(self.model, field):
            raise AttributeError(f"Model {self.model.__name__} has no field {field}")

        query = select(self.model).where(getattr(self.model, field) == value)
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return result.scalar_one_or_none()

    @log_database_queries
    async def get_by_field_many(
        self,
        session: AsyncSession,
        *,
        field_name: str,
        field_value: Any,
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[ModelType]:
        """
        Get many objects by field value

        Args:
            session: Database session
            field_name: Field name
            field_value: Field value
            skip: Skip number of objects
            limit: Limit number of objects

        Returns:
            List of objects
        """
        if not hasattr(self.model, field_name):
            raise AttributeError(
                f"Model {self.model.__name__} has no field {field_name}"
            )

        if not order_by:
            order_by = self.model.id

        query = (
            select(self.model)
            .where(getattr(self.model, field_name) == field_value)
            .offset(skip)
            .limit(limit)
            .order_by(order_by)
        )

        # Loading related objects
        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    @log_database_queries
    async def get_by_fields(
        self,
        session: AsyncSession,
        *,
        fields: Dict[str, Any],
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> Optional[ModelType]:
        """
        Get the first object matching any of the given fields (OR semantics).
        Returns the first matching object ordered by `order_by` (default: id).
        If multiple matches are possible, use get_by_fields_many.

        Args:
            session: Database session
            fields: dict of fields {name: value}
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            Single object or None if not found
        """
        filter_conditions = []

        for field_name, field_value in fields.items():
            if not hasattr(self.model, field_name):
                raise AttributeError(
                    f"Model {self.model.__name__} has no field {field_name}"
                )
            if field_value is not None:
                filter_conditions.append(getattr(self.model, field_name) == field_value)

        if not filter_conditions:
            return None

        if not order_by:
            order_by = self.model.id

        query = (
            select(self.model)
            .where(or_(*filter_conditions))
            .order_by(order_by)
            .limit(1)
        )

        query = self._add_related(query, relationships)

        result = await session.execute(query)

        return result.scalar_one_or_none()

    @log_database_queries
    async def get_by_fields_many(
        self,
        session: AsyncSession,
        *,
        fields: Dict[str, Any],
        skip: int = 0,
        limit: int = 100,
        order_by: Any = None,
        relationships: Optional[List[str]] = None,
    ) -> List[ModelType]:
        """
        Get many objects by multiple field values (OR semantics).
        Objects are returned if at least one field matches.

        Args:
            session: Database session
            fields: dict of fields {name: value}
            skip: Skip number of objects
            limit: Limit number of objects
            order_by: Order by clause
            relationships: List of relationship names to load

        Returns:
            List of found objects
        """
        filter_conditions = []

        for field_name, field_value in fields.items():
            if not hasattr(self.model, field_name):
                raise AttributeError(
                    f"Model {self.model.__name__} has no field {field_name}"
                )
            if field_value is not None:
                filter_conditions.append(getattr(self.model, field_name) == field_value)

        if not filter_conditions:
            return []

        if not order_by:
            order_by = self.model.id

        query = (
            select(self.model)
            .where(or_(*filter_conditions))
            .offset(skip)
            .limit(limit)
            .order_by(order_by)
        )

        query = self._add_related(query, relationships)

        result = await session.execute(query)
        return list(result.scalars().all())

    # ==================== CREATE ====================

    @log_database_queries
    async def create(
        self,
        session: AsyncSession,
        *,
        object_in: Union[CreateSchemaType, Dict[str, Any]],
    ) -> ModelType:
        """
        Create object.
        Does not commit — caller (service layer) is responsible for commit/rollback.

        Args:
            session: Database session
            object_in: Object data

        Returns:
            Created object
        """
        if isinstance(object_in, dict):
            create_data = object_in
        else:
            create_data = object_in.model_dump(exclude_unset=True)

        database_object = self.model(**create_data)
        session.add(database_object)
        await session.flush()
        return database_object

    # ==================== UPDATE ====================

    @log_database_queries
    async def update(
        self,
        session: AsyncSession,
        *,
        id: int,
        object_in: Union[UpdateSchemaType, Dict[str, Any]],
    ) -> Optional[ModelType]:
        """
        Update an object with the given data.
        Does not commit — caller (service layer) is responsible for commit/rollback.

        Args:
            session: Database session
            id: id of object to update
            object_in: Object data

        Returns:
            Updated object
        """
        database_object = await self.get(session, id)

        if not database_object:
            return None

        if isinstance(object_in, dict):
            update_data = object_in
        else:
            update_data = object_in.model_dump(exclude_unset=True)

        # Update every field
        for field_name, field_value in update_data.items():
            self._update_field(database_object, field_name, field_value)

        await session.flush()
        return database_object

    @log_database_queries
    async def update_by_field(
        self,
        session: AsyncSession,
        *,
        field: str,
        value: Any,
        update_data: Dict[str, Any],
    ) -> Optional[ModelType]:
        """
        Update the first object matching the given field.
        Does not commit — caller (service layer) is responsible for commit/rollback.

        Args:
            session: Database session
            field: Field name
            value: Field value
            update_data: Data to update

        Returns:
            Updated object or None if not found
        """
        # Get object
        database_object = await self.get_by_field(
            session=session, field=field, value=value
        )

        if not database_object:
            return None

        # Update fields
        for field_name, field_value in update_data.items():
            self._update_field(database_object, field_name, field_value)

        await session.flush()
        return database_object

    @log_database_queries
    async def update_field(
        self,
        session: AsyncSession,
        *,
        id: int,
        field: str,
        value: Any,
    ) -> Optional[ModelType]:
        """
        Update single field of an object
        Does not commit — caller (service layer) is responsible for commit/rollback.

        Args:
            session: Database session
            id: Object id
            field: Field name
            value: Field value

        Returns:
            Updated object or None if not found
        """
        # Get object
        object = await self.get(session, id)
        if not object:
            return None

        # Update field
        self._update_field(object, field, value)

        await session.flush()
        return object

    @log_database_queries
    async def update_fields(
        self,
        session: AsyncSession,
        *,
        id: int,
        fields: Dict[str, Any],
    ) -> Optional[ModelType]:
        """
        Update multiple fields of an object.
        Does not commit — caller (service layer) is responsible for commit/rollback.

        Args:
            session: Database session
            id: Object id
            fields: Mapping of field names to new values

        Returns:
            Updated object or None if not found
        """
        # Get object
        object = await self.get(session, id)
        if not object:
            return None

        # Update fields
        for field_name, field_value in fields.items():
            self._update_field(object, field_name, field_value)

        await session.flush()
        return object

    # ==================== DELETE ====================

    @log_database_queries
    async def delete(self, session: AsyncSession, *, id: int) -> Optional[ModelType]:
        """
        Delete object by id
        Does not commit — caller (service layer) is responsible for commit/rollback.

        Args:
            session: Database session
            id: int

        Returns:
            Deleted object or None if not found
        """
        result = await session.execute(select(self.model).where(self.model.id == id))

        obj = result.scalar_one_or_none()

        if obj:
            await session.delete(obj)
            await session.flush()

        return obj

    # ==================== OTHER ====================

    @log_database_queries
    async def is_exists(self, session: AsyncSession, *, id: int) -> bool:
        """
        Check whether an object with the given id exists.

        Args:
            session: Database session
            id: int

        Returns:
            bool: True if object exists, False otherwise
        """
        result = await session.execute(
            select(self.model.id).where(self.model.id == id).limit(1)
        )
        return result.scalar_one_or_none() is not None

    @log_database_queries
    async def records_count(self, session: AsyncSession) -> int:
        """
        Count all records of the model.

        Args:
            session: Database session

        Returns:
            int: Records count
        """
        result = await session.execute(select(func.count()).select_from(self.model))
        return result.scalar_one()

    # ==================== HELPERS ====================

    def _add_related(
        self,
        query: Select,
        relationships: Optional[List[str]],
    ) -> Select:
        """
        Add to query selectinload of given relationships.

        Args:
            query: Select object (select() sqlalchemy.orm method)
            relationships: List of relationship names to load

        Returns:
            Updated given query with given relationships
        """
        if relationships:
            for rel in relationships:
                query = query.options(selectinload(getattr(self.model, rel)))
        return query

    def _update_field(self, object: ModelType, field: str, value: Any) -> None:
        """
        Update a single field in memory; performs no I/O.

        Args:
            object: updated object
            field: field name (str)
            value: new field value

        Raises:
            AttributeError: if field not exists
            PermissionError: if field is protected
        """
        if field in self._protected_fields:
            raise PermissionError(f"Can not change protected field: {field}")

        if hasattr(self.model, field):
            setattr(object, field, value)
        else:
            raise AttributeError(f"Model {self.model.__name__} has no field '{field}'")
