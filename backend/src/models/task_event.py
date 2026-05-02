"""
TaskEvent SQLModel definition.

Represents audit log entries for task lifecycle events.
"""

import uuid
from datetime import datetime
from typing import Dict, Any
from uuid import UUID
from enum import Enum

from sqlmodel import Field, SQLModel, Column
from sqlalchemy.dialects.postgresql import JSON


class TaskEventType(str, Enum):
    """Task event types for audit logging."""
    CREATED = "created"
    UPDATED = "updated"
    COMPLETED = "completed"
    REOPENED = "reopened"
    DELETED = "deleted"
    DUE_DATE_SET = "due_date_set"
    DUE_DATE_CHANGED = "due_date_changed"
    PRIORITY_CHANGED = "priority_changed"
    TAG_ADDED = "tag_added"
    TAG_REMOVED = "tag_removed"
    REMINDER_SENT = "reminder_sent"
    RECURRING_INSTANCE_GENERATED = "recurring_instance_generated"


class TaskEventBase(SQLModel):
    """
    Base TaskEvent schema with shared fields.
    """

    event_type: TaskEventType = Field(
        ...,
        description="Type of event",
    )
    event_data: Dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(JSON),
        description="Event-specific payload",
    )


class TaskEvent(TaskEventBase, table=True):
    """
    Database TaskEvent model.

    Represents an event log entry stored in the database.
    Events are immutable (no updates or deletes).
    """

    __tablename__ = "task_events"

    id: UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        description="Unique event identifier (UUID)",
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
        description="User who triggered the event",
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        index=True,
        description="When the event occurred (UTC)",
    )


class TaskEventCreate(SQLModel):
    """
    Schema for task event creation input.
    """

    event_type: TaskEventType = Field(
        ...,
        description="Type of event",
    )
    task_id: UUID = Field(
        ...,
        description="Associated task identifier",
    )
    event_data: Dict[str, Any] = Field(
        default_factory=dict,
        description="Event-specific payload",
    )


class TaskEventResponse(TaskEventBase):
    """
    Schema for task event response.
    """

    id: UUID
    task_id: UUID
    user_id: UUID
    timestamp: datetime

    class Config:
        """Pydantic configuration for ORM mode."""
        from_attributes = True
