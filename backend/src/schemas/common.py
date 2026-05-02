"""
Common API response schemas.

Provides standardized response formats for all API endpoints.
All responses follow the structure: { success, data, error }
"""

from datetime import datetime
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, Field

# Type variable for generic response data
T = TypeVar("T")


class ErrorDetail(BaseModel):
    """
    Standardized error detail structure.
    
    Provides consistent error information across all API endpoints.
    """

    code: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[dict] = Field(None, description="Additional error context")


class APIResponse(BaseModel, Generic[T]):
    """
    Generic API response wrapper.
    
    All successful API responses should use this schema to ensure
    consistent response format.
    
    Attributes:
        success: Indicates if the request was successful.
        data: The response payload (generic type).
        error: Error details if the request failed.
        timestamp: When the response was generated.
    """

    success: bool = Field(True, description="Whether the request was successful")
    data: Optional[T] = Field(None, description="Response payload")
    error: Optional[ErrorDetail] = Field(None, description="Error details if failed")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Response generation timestamp",
    )

    class Config:
        """Pydantic configuration."""

        from_attributes = True
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {"id": "123", "title": "Example"},
                "error": None,
                "timestamp": "2024-01-01T00:00:00Z",
            }
        }


class APIErrorResponse(BaseModel):
    """
    Standardized error response for failed requests.
    
    Used for returning consistent error responses across all endpoints.
    """

    success: bool = Field(False, description="Always false for error responses")
    data: None = Field(None, description="Always null for error responses")
    error: ErrorDetail = Field(..., description="Error details")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Response generation timestamp",
    )

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "success": False,
                "data": None,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid input data",
                    "details": {"field": "title", "reason": "required"},
                },
                "timestamp": "2024-01-01T00:00:00Z",
            }
        }


class PaginatedResponse(BaseModel, Generic[T]):
    """
    Paginated response for list endpoints.
    
    Wraps a list of items with pagination metadata.
    """

    items: list[T] = Field(..., description="List of items in this page")
    total: int = Field(..., description="Total number of items across all pages")
    page: int = Field(..., description="Current page number (1-indexed)")
    page_size: int = Field(..., description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")
    has_next: bool = Field(..., description="Whether there is a next page")
    has_prev: bool = Field(..., description="Whether there is a previous page")

    class Config:
        """Pydantic configuration."""

        from_attributes = True
