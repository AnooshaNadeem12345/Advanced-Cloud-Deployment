"""
Tag SQLModel definition.

Represents user-defined labels for categorizing tasks.
"""

import uuid
from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlmodel import Field, SQLModel


class TagBase(SQLModel):
    """
    Base Tag schema with shared fields.
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Tag name (unique per user)",
    )
    color: str = Field(
        default="#3B82F6",
        regex="^#[0-9A-Fa-f]{6}$",
        description="Hex color code for visual distinction",
    )


class Tag(TagBase, table=True):
    """
    Database Tag model.

    Represents a tag stored in the database.
    Tag names are unique per user (case-insensitive).
    """

    __tablename__ = "tags"

    id: UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        description="Unique tag identifier (UUID)",
    )
    user_id: UUID = Field(
        ...,
        nullable=False,
        index=True,
        description="Owning user's identifier",
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Tag creation timestamp (UTC)",
    )


class TagCreate(SQLModel):
    """
    Schema for tag creation input.
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Tag name (required, 1-50 characters)",
    )
    color: Optional[str] = Field(
        None,
        regex="^#[0-9A-Fa-f]{6}$",
        description="Hex color code (optional, defaults to #3B82F6)",
    )


class TagUpdate(SQLModel):
    """
    Schema for tag update input.
    """

    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=50,
        description="Tag name (optional)",
    )
    color: Optional[str] = Field(
        None,
        regex="^#[0-9A-Fa-f]{6}$",
        description="Hex color code (optional)",
    )


class TagResponse(TagBase):
    """
    Schema for tag response.
    """

    id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        """Pydantic configuration for ORM mode."""
        from_attributes = True


class TaskTag(SQLModel, table=True):
    """
    Junction table for many-to-many relationship between tasks and tags.
    """

    __tablename__ = "task_tags"

    task_id: UUID = Field(
        ...,
        foreign_key="tasks.id",
        primary_key=True,
        description="Task identifier",
    )
    tag_id: UUID = Field(
        ...,
        foreign_key="tags.id",
        primary_key=True,
        description="Tag identifier",
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Association creation timestamp (UTC)",
    )
