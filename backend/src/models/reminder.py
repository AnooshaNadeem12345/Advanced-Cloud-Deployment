"""
Reminder SQLModel definition.

Represents notification configuration for task deadlines.
"""

import uuid
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from enum import Enum

from sqlmodel import Field, SQLModel, Column
from sqlalchemy.dialects.postgresql import JSON


class ReminderStatus(str, Enum):
    """Reminder delivery status."""
    PENDING = "pending"
    SENT = "sent"
    SNOOZED = "snoozed"
    CANCELLED = "cancelled"


class NotificationChannel(str, Enum):
    """Notification delivery channels."""
    IN_APP = "in_app"
    EMAIL = "email"
    PUSH = "push"


class ReminderBase(SQLModel):
    """
    Base Reminder schema with shared fields.
    """

    reminder_time: datetime = Field(
        ...,
        description="Absolute time when reminder should fire (UTC)",
    )
    reminder_offset: Optional[str] = Field(
        None,
        description="Relative offset from due date (e.g., '-1 day', '-2 hours')",
    )
    channels: List[str] = Field(
        default_factory=lambda: ["in_app"],
        sa_column=Column(JSON),
        description="Delivery channels for this reminder",
    )


class Reminder(ReminderBase, table=True):
    """
    Database Reminder model.

    Represents a reminder configuration stored in the database.
    """

    __tablename__ = "reminders"

    id: UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        description="Unique reminder identifier (UUID)",
    )
    task_id: UUID = Field(
        ...,
        foreign_key="tasks.id",
        nullable=False,
        description="Associated task identifier",
    )
    user_id: UUID = Field(
        ...,
        nullable=False,
        index=True,
        description="Owning user's identifier",
    )
    status: ReminderStatus = Field(
        default=ReminderStatus.PENDING,
        description="Current reminder status",
    )
    snoozed_until: Optional[datetime] = Field(
        None,
        description="If snoozed, when to re-trigger",
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Reminder creation timestamp (UTC)",
    )


class ReminderCreate(SQLModel):
    """
    Schema for reminder creation input.
    """

    reminder_offset: str = Field(
        ...,
        description="Relative offset from due date (e.g., '-1 day', '-2 hours')",
    )
    channels: List[str] = Field(
        default_factory=lambda: ["in_app"],
        description="Delivery channels (in_app, email, push)",
    )


class ReminderResponse(ReminderBase):
    """
    Schema for reminder response.
    """

    id: UUID
    task_id: UUID
    user_id: UUID
    status: ReminderStatus
    snoozed_until: Optional[datetime]
    created_at: datetime

    class Config:
        """Pydantic configuration for ORM mode."""
        from_attributes = True
