"""
Conversation Repository for database operations.

Provides data access methods for Conversation entities.
All queries are filtered by user_id to enforce user ownership.
"""

import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.conversation import Conversation

logger = logging.getLogger(__name__)


class ConversationRepository:
    """
    Repository for Conversation database operations.

    All methods enforce user ownership by filtering queries by user_id.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize the ConversationRepository with a database session.

        Args:
            session: Async SQLAlchemy session for database operations.
        """
        self.session = session

    async def create_conversation(self, user_id: UUID) -> Conversation:
        """
        Create a new conversation for a specific user.

        Args:
            user_id: UUID of the owning user.

        Returns:
            Conversation: The newly created conversation.
        """
        conversation = Conversation(user_id=user_id)
        self.session.add(conversation)
        await self.session.flush()
        await self.session.refresh(conversation)
        logger.info("Conversation created: id=%s, user_id=%s", conversation.id, user_id)
        return conversation

    async def get_conversation(
        self, conversation_id: UUID, user_id: UUID
    ) -> Optional[Conversation]:
        """
        Get a specific conversation by id, filtered by user_id.

        Returns None if the conversation doesn't exist or doesn't belong to the user.

        Args:
            conversation_id: UUID of the conversation to retrieve.
            user_id: UUID of the owning user (for ownership verification).

        Returns:
            Optional[Conversation]: The conversation if found and owned by user, None otherwise.
        """
        query = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
        )
        result = await self.session.execute(query)
        conversation = result.scalar_one_or_none()
        if conversation:
            logger.debug("Retrieved conversation: id=%s, user_id=%s", conversation_id, user_id)
        else:
            logger.debug(
                "Conversation not found: id=%s, user_id=%s", conversation_id, user_id
            )
        return conversation
