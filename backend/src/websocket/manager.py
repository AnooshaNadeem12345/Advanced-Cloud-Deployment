"""
WebSocket connection manager using Socket.IO.

Manages real-time connections for task updates.
"""

import logging
from typing import Dict, Set
from uuid import UUID

import socketio
import redis.asyncio as redis

from ..core.config import settings

logger = logging.getLogger(__name__)


class WebSocketManager:
    """
    Manages WebSocket connections using Socket.IO.

    Implements per-user rooms for efficient message routing.
    """

    def __init__(self):
        """Initialize the WebSocket manager."""
        self.sio = socketio.AsyncServer(
            async_mode='asgi',
            cors_allowed_origins='*',  # Configure based on settings.FRONTEND_URL
            logger=True,
            engineio_logger=True
        )
        self.redis_client: redis.Redis = None
        self._user_connections: Dict[str, Set[str]] = {}  # user_id -> set of session_ids

    async def initialize(self):
        """Initialize Redis connection for multi-instance support."""
        if settings.redis_url:
            self.redis_client = redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            logger.info("WebSocketManager initialized with Redis")
        else:
            logger.warning("WebSocketManager initialized without Redis (single instance only)")

    async def close(self):
        """Close Redis connection."""
        if self.redis_client:
            await self.redis_client.close()
            logger.info("WebSocketManager closed")

    def get_user_room(self, user_id: UUID) -> str:
        """
        Get the room name for a user.

        Args:
            user_id: User identifier

        Returns:
            Room name (e.g., "user:uuid")
        """
        return f"user:{user_id}"

    async def join_user_room(self, sid: str, user_id: UUID):
        """
        Add a client to their user room.

        Args:
            sid: Socket.IO session ID
            user_id: User identifier
        """
        room = self.get_user_room(user_id)
        await self.sio.enter_room(sid, room)

        # Track connection
        user_id_str = str(user_id)
        if user_id_str not in self._user_connections:
            self._user_connections[user_id_str] = set()
        self._user_connections[user_id_str].add(sid)

        logger.info(f"Client {sid} joined room {room}")

    async def leave_user_room(self, sid: str, user_id: UUID):
        """
        Remove a client from their user room.

        Args:
            sid: Socket.IO session ID
            user_id: User identifier
        """
        room = self.get_user_room(user_id)
        await self.sio.leave_room(sid, room)

        # Remove connection tracking
        user_id_str = str(user_id)
        if user_id_str in self._user_connections:
            self._user_connections[user_id_str].discard(sid)
            if not self._user_connections[user_id_str]:
                del self._user_connections[user_id_str]

        logger.info(f"Client {sid} left room {room}")

    async def emit_to_user(self, user_id: UUID, event: str, data: dict):
        """
        Emit an event to all connections for a specific user.

        Args:
            user_id: User identifier
            event: Event name
            data: Event payload
        """
        room = self.get_user_room(user_id)
        await self.sio.emit(event, data, room=room)
        logger.debug(f"Emitted {event} to room {room}")

    async def emit_task_event(self, user_id: UUID, event_type: str, task_data: dict):
        """
        Emit a task-related event to a user.

        Args:
            user_id: User identifier
            event_type: Event type (e.g., "task.created")
            task_data: Task data payload
        """
        await self.emit_to_user(user_id, event_type, task_data)

    def get_connected_users(self) -> Set[str]:
        """
        Get set of currently connected user IDs.

        Returns:
            Set of user ID strings
        """
        return set(self._user_connections.keys())

    def get_user_connection_count(self, user_id: UUID) -> int:
        """
        Get number of active connections for a user.

        Args:
            user_id: User identifier

        Returns:
            Number of active connections
        """
        return len(self._user_connections.get(str(user_id), set()))


# Global WebSocket manager instance
_ws_manager: WebSocketManager = None


def get_ws_manager() -> WebSocketManager:
    """Get or create the global WebSocket manager instance."""
    global _ws_manager
    if _ws_manager is None:
        _ws_manager = WebSocketManager()
    return _ws_manager
