"""
RecurringPattern SQLModel definition.

Represents recurrence rules for generating task instances.
"""

import uuid
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from enum import Enum

from sqlmodel import Field, SQLModel, Column
from sqlalchemy.dialects.postgresql import JSON


class RecurrenceFrequency(str, Enum):
    """Recurrence frequency options."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class RecurringPatternBase(SQLModel):
    """
    Base RecurringPattern schema with shared fields.
    """

    frequency: RecurrenceFrequency = Field(
        ...,
        description="Base frequency (daily, weekly, monthly, yearly)",
    )
    interval: int = Field(
        default=1,
        ge=1,
        le=365,
        description="Interval between occurrences (e.g., every 2 weeks)",
    )
    by_weekday: Optional[List[int]] = Field(
        None,
        sa_column=Column(JSON),
        description="Days of week (0=Monday, 6=Sunday) for weekly recurrence",
    )
    by_monthday: Optional[int] = Field(
        None,
        ge=1,
        le=31,
        description="Day of month for monthly recurrence",
    )
    by_month: Optional[int] = Field(
        None,
        ge=1,
        le=12,
        description="Month for yearly recurrence",
    )
    start_date: datetime = Field(
        ...,
        description="First occurrence date",
    )
    end_date: Optional[datetime] = Field(
        None,
        description="Last occurrence date (null = infinite)",
    )
    rrule_string: str = Field(
        ...,
        description="RFC 5545 RRULE string for complex patterns",
    )


class RecurringPattern(RecurringPatternBase, table=True):
    """
    Database RecurringPattern model.

    Represents a recurrence pattern stored in the database.
    """

    __tablename__ = "recurring_patterns"

    id: UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        description="Unique pattern identifier (UUID)",
    )
    task_id: UUID = Field(
        ...,
        foreign_key="tasks.id",
        nullable=False,
        unique=True,
        description="Associated parent task identifier",
    )
    user_id: UUID = Field(
        ...,
        nullable=False,
        index=True,
        description="Owning user's identifier",
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Pattern creation timestamp (UTC)",
    )


class RecurringPatternCreate(SQLModel):
    """
    Schema for recurring pattern creation input.
    """

    frequency: RecurrenceFrequency = Field(
        ...,
        description="Base frequency (daily, weekly, monthly, yearly)",
    )
    interval: int = Field(
        default=1,
        ge=1,
        le=365,
        description="Interval between occurrences",
    )
    by_weekday: Optional[List[int]] = Field(
        None,
        description="Days of week (0=Monday, 6=Sunday)",
    )
    by_monthday: Optional[int] = Field(
        None,
        ge=1,
        le=31,
        description="Day of month",
    )
    start_date: datetime = Field(
        ...,
        description="First occurrence date",
    )
    end_date: Optional[datetime] = Field(
        None,
        description="Last occurrence date (optional)",
    )


class RecurringPatternResponse(RecurringPatternBase):
    """
    Schema for recurring pattern response.
    """

    id: UUID
    task_id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        """Pydantic configuration for ORM mode."""
        from_attributes = True
