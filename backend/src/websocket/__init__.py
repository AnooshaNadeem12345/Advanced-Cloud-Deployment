"""
WebSocket infrastructure for real-time updates.

This module provides Socket.IO-based WebSocket connections for
real-time task synchronization across devices.
"""

from .manager import WebSocketManager, get_ws_manager
from .handlers import register_handlers

__all__ = [
    "WebSocketManager",
    "get_ws_manager",
    "register_handlers",
]
