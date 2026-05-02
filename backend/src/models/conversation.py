"""
Conversation SQLModel definition.
"""

import uuid
from datetime import datetime
from uuid import UUID

from sqlalchemy import Column, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlmodel import Field, SQLModel


class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        description="Unique conversation identifier",
    )
    user_id: UUID = Field(
        default=uuid.UUID("00000000-0000-0000-0000-000000000000"),
        sa_column=Column(PG_UUID(as_uuid=True), nullable=False),
        description="Owning user's identifier",
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow},
    )

    __table_args__ = (
        Index("ix_conversations_user_id", "user_id"),
    )
