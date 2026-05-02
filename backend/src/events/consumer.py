"""
Event consumer for Redis Streams.

Consumes task lifecycle events from Redis Streams for processing.
"""

import asyncio
import json
import logging
from typing import Dict, Any, Callable, Optional

import redis.asyncio as redis

from ..core.config import settings

logger = logging.getLogger(__name__)


class EventConsumer:
    """
    Consumes events from Redis Streams.

    Implements consumer group pattern for parallel processing.
    """

    def __init__(
        self,
        stream_key: str,
        consumer_group: str,
        consumer_name: str,
        redis_client: Optional[redis.Redis] = None
    ):
        """
        Initialize the event consumer.

        Args:
            stream_key: Redis stream key to consume from
            consumer_group: Consumer group name
            consumer_name: Unique consumer name within the group
            redis_client: Optional Redis client
        """
        self.stream_key = stream_key
        self.consumer_group = consumer_group
        self.consumer_name = consumer_name
        self.redis_client = redis_client
        self._initialized = False
        self._running = False
        self._handlers: Dict[str, Callable] = {}

    async def initialize(self):
        """Initialize Redis connection and create consumer group."""
        if not self._initialized:
            if self.redis_client is None:
                self.redis_client = redis.from_url(
                    settings.redis_url,
                    encoding="utf-8",
                    decode_responses=True
                )

            # Create consumer group if it doesn't exist
            try:
                await self.redis_client.xgroup_create(
                    self.stream_key,
                    self.consumer_group,
                    id="0",
                    mkstream=True
                )
                logger.info(f"Created consumer group {self.consumer_group} for {self.stream_key}")
            except redis.ResponseError as e:
                if "BUSYGROUP" not in str(e):
                    raise
                logger.info(f"Consumer group {self.consumer_group} already exists")

            self._initialized = True
            logger.info(f"EventConsumer {self.consumer_name} initialized")

    async def close(self):
        """Close Redis connection."""
        self._running = False
        if self.redis_client and self._initialized:
            await self.redis_client.close()
            logger.info(f"EventConsumer {self.consumer_name} closed")

    def register_handler(self, event_type: str, handler: Callable):
        """
        Register an event handler for a specific event type.

        Args:
            event_type: Event type to handle (e.g., "task.created")
            handler: Async function to handle the event
        """
        self._handlers[event_type] = handler
        logger.info(f"Registered handler for {event_type}")

    async def start(self):
        """Start consuming events from the stream."""
        if not self._initialized:
            await self.initialize()

        self._running = True
        logger.info(f"EventConsumer {self.consumer_name} started")

        while self._running:
            try:
                # Read new messages from the stream
                messages = await self.redis_client.xreadgroup(
                    self.consumer_group,
                    self.consumer_name,
                    {self.stream_key: ">"},
                    count=10,
                    block=5000  # Block for 5 seconds
                )

                if messages:
                    for stream, events in messages:
                        for event_id, event_data in events:
                            await self._process_event(event_id, event_data)

            except asyncio.CancelledError:
                logger.info(f"EventConsumer {self.consumer_name} cancelled")
                break
            except Exception as e:
                logger.error(f"Error consuming events: {e}")
                await asyncio.sleep(5)  # Wait before retrying

    async def _process_event(self, event_id: str, event_data: Dict[str, Any]):
        """
        Process a single event.

        Args:
            event_id: Redis event ID
            event_data: Event payload
        """
        try:
            event_type = event_data.get("event_type")
            data = json.loads(event_data.get("data", "{}"))

            # Find and execute handler
            handler = self._handlers.get(event_type)
            if handler:
                await handler(event_data, data)
                logger.debug(f"Processed event {event_type}: {event_id}")
            else:
                logger.warning(f"No handler for event type {event_type}")

            # Acknowledge the message
            await self.redis_client.xack(
                self.stream_key,
                self.consumer_group,
                event_id
            )

        except Exception as e:
            logger.error(f"Error processing event {event_id}: {e}")
            # Event will remain in pending list for retry
