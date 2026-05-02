"""
Event publishing and consumption infrastructure.

This module provides Redis Streams-based event publishing and consumption
for real-time task updates and asynchronous processing.
"""

from .publisher import EventPublisher, get_event_publisher
from .consumer import EventConsumer
from .schemas import (
    TaskCreatedEvent,
    TaskUpdatedEvent,
    TaskCompletedEvent,
    TaskDeletedEvent,
    DueDateSetEvent,
    PriorityChangedEvent,
    TagAddedEvent,
    ReminderSentEvent,
)

__all__ = [
    "EventPublisher",
    "get_event_publisher",
    "EventConsumer",
    "TaskCreatedEvent",
    "TaskUpdatedEvent",
    "TaskCompletedEvent",
    "TaskDeletedEvent",
    "DueDateSetEvent",
    "PriorityChangedEvent",
    "TagAddedEvent",
    "ReminderSentEvent",
]
