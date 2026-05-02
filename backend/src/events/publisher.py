"""
Event publisher for Redis Streams.

Publishes task lifecycle events to Redis Streams for real-time updates.
"""

import json
import logging
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

import redis.asyncio as redis
from pydantic import BaseModel

from ..core.config import settings

logger = logging.getLogger(__name__)


class EventPublisher:
    """
    Publishes events to Redis Streams.

    Events are published to stream keys based on event type:
    - task:events - All task-related events
    - reminder:events - Reminder-related events
    """

    def __init__(self, redis_client: Optional[redis.Redis] = None):
        """
        Initialize the event publisher.

        Args:
            redis_client: Optional Redis client. If not provided, creates a new one.
        """
        self.redis_client = redis_client
        self._initialized = False

    async def initialize(self):
        """Initialize Redis connection if not provided."""
        if not self._initialized:
            if self.redis_client is None:
                self.redis_client = redis.from_url(
                    settings.redis_url,
                    encoding="utf-8",
                    decode_responses=True
                )
            self._initialized = True
            logger.info("EventPublisher initialized")

    async def close(self):
        """Close Redis connection."""
        if self.redis_client and self._initialized:
            await self.redis_client.close()
            logger.info("EventPublisher closed")

    async def publish_event(
        self,
        stream_key: str,
        event_type: str,
        user_id: UUID,
        data: Dict[str, Any]
    ) -> str:
        """
        Publish an event to a Redis Stream.

        Args:
            stream_key: Redis stream key (e.g., "task:events")
            event_type: Type of event (e.g., "task.created")
            user_id: User who triggered the event
            data: Event payload

        Returns:
            Event ID from Redis
        """
        if not self._initialized:
            await self.initialize()

        event_id = str(uuid4())
        timestamp = datetime.utcnow().isoformat()

        event_data = {
            "event_id": event_id,
            "event_type": event_type,
            "user_id": str(user_id),
            "timestamp": timestamp,
            "data": json.dumps(data)
        }

        try:
            redis_event_id = await self.redis_client.xadd(
                stream_key,
                event_data,
                maxlen=10000  # Keep last 10,000 events
            )
            logger.info(f"Published event {event_type} to {stream_key}: {redis_event_id}")
            return redis_event_id
        except Exception as e:
            logger.error(f"Failed to publish event {event_type}: {e}")
            raise

    async def publish_task_event(
        self,
        event_type: str,
        user_id: UUID,
        task_id: UUID,
        data: Dict[str, Any]
    ):
        """
        Publish a task-related event.

        Args:
            event_type: Type of event (e.g., "task.created")
            user_id: User who triggered the event
            task_id: Task identifier
            data: Event payload
        """
        event_data = {
            "task_id": str(task_id),
            **data
        }
        await self.publish_event("task:events", event_type, user_id, event_data)

    async def publish_reminder_event(
        self,
        event_type: str,
        user_id: UUID,
        reminder_id: UUID,
        data: Dict[str, Any]
    ):
        """
        Publish a reminder-related event.

        Args:
            event_type: Type of event (e.g., "reminder.sent")
            user_id: User who triggered the event
            reminder_id: Reminder identifier
            data: Event payload
        """
        event_data = {
            "reminder_id": str(reminder_id),
            **data
        }
        await self.publish_event("reminder:events", event_type, user_id, event_data)


# Global event publisher instance
_event_publisher: Optional[EventPublisher] = None


async def get_event_publisher() -> EventPublisher:
    """Get or create the global event publisher instance."""
    global _event_publisher
    if _event_publisher is None:
        _event_publisher = EventPublisher()
        await _event_publisher.initialize()
    return _event_publisher
