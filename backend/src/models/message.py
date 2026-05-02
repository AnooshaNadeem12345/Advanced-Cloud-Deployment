"""
Message SQLModel definition.

Represents a single exchange (user or assistant) within a conversation.
Messages are append-only — never updated or deleted.
"""

import uuid
from datetime import datetime
from uuid import UUID

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlmodel import Field, SQLModel


class Message(SQLModel, table=True):
    """
    Database Message model.

    Represents a single message in a chat conversation.
    Messages are immutable (append-only log).
    All queries must filter by user_id to enforce user ownership.
    """

    __tablename__ = "messages"

    id: UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        description="Unique message identifier (UUID)",
    )
    user_id: UUID = Field(
        ...,
        sa_column=Column(PG_UUID(as_uuid=True), nullable=False),
        description="Owning user's identifier (enforced at repository layer)",
    )
    conversation_id: UUID = Field(
        ...,
        sa_column=Column(
            PG_UUID(as_uuid=True),
            nullable=False,
        ),
        description="Parent conversation ID",
    )
    role: str = Field(
        ...,
        description="Message sender role: 'user' or 'assistant'",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Message text content (1-10000 characters)",
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Message creation timestamp (UTC)",
    )
