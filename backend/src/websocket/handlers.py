"""
WebSocket event handlers for Socket.IO.

Handles connection, disconnection, and authentication.
"""

import logging
from typing import Dict, Any

from ..websocket.manager import get_ws_manager
from ..core.security import verify_token

logger = logging.getLogger(__name__)


def register_handlers(sio):
    """
    Register Socket.IO event handlers.

    Args:
        sio: Socket.IO server instance
    """
    ws_manager = get_ws_manager()

    @sio.event
    async def connect(sid: str, environ: Dict[str, Any], auth: Dict[str, Any]):
        """
        Handle client connection.

        Authenticates the client using JWT token from auth data.
        """
        try:
            # Extract token from auth data
            token = auth.get('token') if auth else None
            if not token:
                logger.warning(f"Connection {sid} rejected: No token provided")
                return False

            # Decode and verify JWT token
            try:
                user_id = verify_token(token)  # Returns UUID directly

                # Store user_id in session
                async with sio.session(sid) as session:
                    session['user_id'] = user_id

                # Join user room
                await ws_manager.join_user_room(sid, user_id)

                logger.info(f"Client {sid} connected as user {user_id}")
                return True

            except Exception as e:
                logger.error(f"Token validation failed for {sid}: {e}")
                return False

        except Exception as e:
            logger.error(f"Connection error for {sid}: {e}")
            return False

    @sio.event
    async def disconnect(sid: str):
        """
        Handle client disconnection.

        Removes client from their user room.
        """
        try:
            # Get user_id from session
            async with sio.session(sid) as session:
                user_id = session.get('user_id')

            if user_id:
                await ws_manager.leave_user_room(sid, user_id)
                logger.info(f"Client {sid} disconnected (user {user_id})")
            else:
                logger.info(f"Client {sid} disconnected (no user)")

        except Exception as e:
            logger.error(f"Disconnect error for {sid}: {e}")

    @sio.event
    async def ping(sid: str):
        """
        Handle ping event for connection health check.

        Returns:
            Pong response
        """
        return {'status': 'pong'}

    logger.info("WebSocket handlers registered")
