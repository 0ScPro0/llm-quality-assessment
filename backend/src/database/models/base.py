"""Declarative base shared by all ORM models."""

from sqlalchemy.orm import DeclarativeBase

from database.models.mixins import CommonMixin


class Base(CommonMixin, DeclarativeBase):
    """Base class for all ORM models (common columns and table naming)."""

    __abstract__ = True
