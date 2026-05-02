"""
SavedFilter SQLModel definition.

Represents user-defined filter combinations for quick access.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID

from sqlmodel import Field, SQLModel, Column
from sqlalchemy.dialects.postgresql import JSON


class SavedFilterBase(SQLModel):
    """
    Base SavedFilter schema with shared fields.
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Display name for saved filter",
    )
    filter_criteria: Dict[str, Any] = Field(
        ...,
        sa_column=Column(JSON),
        description="Filter parameters (priority, tags, due_date_range, etc.)",
    )
    is_default: bool = Field(
        default=False,
        description="Whether this is the user's default view",
    )


class SavedFilter(SavedFilterBase, table=True):
    """
    Database SavedFilter model.

    Represents a saved filter configuration stored in the database.
    Filter names are unique per user.
    """

    __tablename__ = "saved_filters"

    id: UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        description="Unique filter identifier (UUID)",
    )
    user_id: UUID = Field(
        ...,
        nullable=False,
        index=True,
        description="Owning user's identifier",
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Filter creation timestamp (UTC)",
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow},
        description="Last modification timestamp (UTC)",
    )


class SavedFilterCreate(SQLModel):
    """
    Schema for saved filter creation input.
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Display name for saved filter",
    )
    filter_criteria: Dict[str, Any] = Field(
        ...,
        description="Filter parameters as JSON object",
    )
    is_default: bool = Field(
        default=False,
        description="Set as default view",
    )


class SavedFilterUpdate(SQLModel):
    """
    Schema for saved filter update input.
    """

    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="Display name (optional)",
    )
    filter_criteria: Optional[Dict[str, Any]] = Field(
        None,
        description="Filter parameters (optional)",
    )
    is_default: Optional[bool] = Field(
        None,
        description="Set as default view (optional)",
    )


class SavedFilterResponse(SavedFilterBase):
    """
    Schema for saved filter response.
    """

    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic configuration for ORM mode."""
        from_attributes = True
