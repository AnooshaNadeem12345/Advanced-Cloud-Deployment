"""
Message Repository for database operations.

Provides data access methods for Message entities.
All queries are filtered by user_id to enforce user ownership.
Messages are append-only — never updated or deleted.
"""

import logging
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.message import Message

logger = logging.getLogger(__name__)


class MessageRepository:
    """
    Repository for Message database operations.

    All methods enforce user ownership by filtering queries by user_id.
    Messages are immutable (append-only).
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize the MessageRepository with a database session.

        Args:
            session: Async SQLAlchemy session for database operations.
        """
        self.session = session

    async def store_message(
        self,
        user_id: UUID,
        conversation_id: UUID,
        role: str,
        content: str,
    ) -> Message:
        """
        Store a new message in the database.

        Args:
            user_id: UUID of the owning user.
            conversation_id: UUID of the parent conversation.
            role: Message role ("user" or "assistant").
            content: Message text content.

        Returns:
            Message: The newly stored message.
        """
        message = Message(
            user_id=user_id,
            conversation_id=conversation_id,
            role=role,
            content=content,
        )
        self.session.add(message)
        await self.session.flush()
        await self.session.refresh(message)
        logger.info(
            "Message stored: id=%s, conversation_id=%s, role=%s",
            message.id,
            conversation_id,
            role,
        )
        return message

    async def get_history(
        self, conversation_id: UUID, user_id: UUID
    ) -> List[Message]:
        """
        Get all messages for a conversation, ordered chronologically.

        Returns messages ordered by created_at ASC to preserve conversation flow.
        Filters by user_id to enforce ownership.

        Args:
            conversation_id: UUID of the conversation to fetch history for.
            user_id: UUID of the owning user (for ownership verification).

        Returns:
            List[Message]: Ordered list of messages for the conversation.
        """
        query = (
            select(Message)
            .where(
                Message.conversation_id == conversation_id,
                Message.user_id == user_id,
            )
            .order_by(Message.created_at.asc())
        )
        result = await self.session.execute(query)
        messages = list(result.scalars().all())
        logger.debug(
            "Retrieved %d messages for conversation_id=%s, user_id=%s",
            len(messages),
            conversation_id,
            user_id,
        )
        return messages
