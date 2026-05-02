"""
SQLModel base and model registry.

This module initializes the SQLModel base class and provides
a central location for model imports.
"""

from sqlmodel import SQLModel

# Import all models here to register them with SQLModel metadata
# This ensures all models are available for Alembic autogeneration
from .task import Task, PriorityLevel  # noqa: F401
from .conversation import Conversation  # noqa: F401
from .message import Message  # noqa: F401
from .tag import Tag, TaskTag  # noqa: F401
from .reminder import Reminder, ReminderStatus, NotificationChannel  # noqa: F401
from .recurring_pattern import RecurringPattern, RecurrenceFrequency  # noqa: F401
from .saved_filter import SavedFilter  # noqa: F401
from .task_event import TaskEvent, TaskEventType  # noqa: F401

__all__ = [
    "SQLModel",
    "Task",
    "PriorityLevel",
    "Conversation",
    "Message",
    "Tag",
    "TaskTag",
    "Reminder",
    "ReminderStatus",
    "NotificationChannel",
    "RecurringPattern",
    "RecurrenceFrequency",
    "SavedFilter",
    "TaskEvent",
    "TaskEventType",
]
