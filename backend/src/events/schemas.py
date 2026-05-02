"""
Event schemas for task lifecycle events.

Defines the structure of events published to Redis Streams.
"""

from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID
from pydantic import BaseModel


class BaseEvent(BaseModel):
    """Base event schema with common fields."""

    event_id: str
    event_type: str
    user_id: UUID
    timestamp: datetime
    data: Dict[str, Any]


class TaskCreatedEvent(BaseModel):
    """Event published when a task is created."""

    event_type: str = "task.created"
    task_id: UUID
    user_id: UUID
    title: str
    description: Optional[str]
    due_date: Optional[datetime]
    priority: Optional[str]
    timestamp: datetime


class TaskUpdatedEvent(BaseModel):
    """Event published when a task is updated."""

    event_type: str = "task.updated"
    task_id: UUID
    user_id: UUID
    changes: Dict[str, Any]
    version: int
    timestamp: datetime


class TaskCompletedEvent(BaseModel):
    """Event published when a task is completed."""

    event_type: str = "task.completed"
    task_id: UUID
    user_id: UUID
    completed_at: datetime
    timestamp: datetime


class TaskDeletedEvent(BaseModel):
    """Event published when a task is deleted."""

    event_type: str = "task.deleted"
    task_id: UUID
    user_id: UUID
    timestamp: datetime


class DueDateSetEvent(BaseModel):
    """Event published when a due date is set."""

    event_type: str = "task.due_date_set"
    task_id: UUID
    user_id: UUID
    due_date: datetime
    timestamp: datetime


class PriorityChangedEvent(BaseModel):
    """Event published when priority is changed."""

    event_type: str = "task.priority_changed"
    task_id: UUID
    user_id: UUID
    old_priority: Optional[str]
    new_priority: str
    timestamp: datetime


class TagAddedEvent(BaseModel):
    """Event published when a tag is added to a task."""

    event_type: str = "task.tag_added"
    task_id: UUID
    user_id: UUID
    tag_id: UUID
    tag_name: str
    timestamp: datetime


class ReminderSentEvent(BaseModel):
    """Event published when a reminder is sent."""

    event_type: str = "task.reminder_sent"
    task_id: UUID
    user_id: UUID
    reminder_id: UUID
    channels: list[str]
    timestamp: datetime
