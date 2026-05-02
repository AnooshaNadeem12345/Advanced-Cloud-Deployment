"""
Task Pydantic schemas for API request/response validation.

Provides validated schemas for task creation, updates, and responses.
All schemas enforce the validation rules defined in the data model.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class TaskCreate(BaseModel):
    """
    Schema for task creation request body.

    Validates input when creating a new task.
    Title is required and must be 1-200 characters.
    Description is optional and max 2000 characters.
    """

    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Task title (required, 1-200 characters)",
        examples=["Complete project documentation"],
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Detailed task description (optional, max 2000 characters)",
        examples=["Write comprehensive documentation for the task API module"],
    )

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "title": "Complete project documentation",
                "description": "Write comprehensive documentation for the task API module",
            }
        }


class TaskUpdate(BaseModel):
    """
    Schema for task update request body.

    All fields are optional. Only provided fields will be updated.
    Title, if provided, must be 1-200 characters.
    Description, if provided, must be max 2000 characters.
    """

    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Task title (optional, 1-200 characters)",
        examples=["Updated task title"],
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Detailed task description (optional, max 2000 characters)",
        examples=["Updated description with more details"],
    )
    completed: Optional[bool] = Field(
        None,
        description="Task completion status (optional)",
        examples=[True],
    )

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "title": "Updated task title",
                "description": "Updated description with more details",
                "completed": True,
            }
        }


class TaskResponse(BaseModel):
    """
    Schema for task response.

    Includes all task fields plus metadata (id, user_id, timestamps).
    Used for API responses to ensure consistent output format.
    """

    id: UUID = Field(..., description="Unique task identifier")
    user_id: UUID = Field(..., description="Owning user's identifier")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    completed: bool = Field(..., description="Task completion status")
    created_at: datetime = Field(..., description="Task creation timestamp (UTC)")
    updated_at: datetime = Field(..., description="Last modification timestamp (UTC)")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "user_id": "660e8400-e29b-41d4-a716-446655440000",
                "title": "Complete project documentation",
                "description": "Write comprehensive documentation for the task API module",
                "completed": False,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z",
            }
        },
    )
