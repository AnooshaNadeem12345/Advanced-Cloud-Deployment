"""
Chat API request and response schemas.

Provides Pydantic models for the chat endpoint.
"""

from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Request schema for the chat endpoint.

    Attributes:
        conversation_id: Optional existing conversation UUID. If omitted, a new conversation is created.
        message: User's natural-language message (1-2000 characters).
    """

    conversation_id: Optional[UUID] = Field(
        default=None,
        description="Existing conversation UUID. If omitted, a new conversation is created.",
    )
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User's natural-language message to the assistant.",
    )


class ToolCallInfo(BaseModel):
    """
    Information about a single MCP tool invocation.

    Attributes:
        tool: Name of the MCP tool that was invoked.
        args: Arguments that were passed to the tool.
    """

    tool: str = Field(..., description="Name of the MCP tool invoked.")
    args: dict = Field(..., description="Arguments passed to the tool.")

    class Config:
        json_schema_extra = {
            "example": {
                "tool": "add_task",
                "args": {"user_id": "550e8400-e29b-41d4-a716-446655440000", "title": "Review budget"},
            }
        }


class ChatResponseData(BaseModel):
    """
    Response data structure for the chat endpoint.

    Attributes:
        conversation_id: The conversation UUID (new or existing).
        response: The assistant's natural-language response.
        tool_calls: List of MCP tools invoked by the agent.
    """

    conversation_id: UUID = Field(..., description="The conversation ID.")
    response: str = Field(..., description="The assistant's natural-language response.")
    tool_calls: List[ToolCallInfo] = Field(
        default_factory=list,
        description="List of MCP tools invoked by the agent.",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
                "response": "I've created the task 'Review the Q2 budget report' for you.",
                "tool_calls": [
                    {
                        "tool": "add_task",
                        "args": {
                            "user_id": "550e8400-e29b-41d4-a716-446655440000",
                            "title": "Review the Q2 budget report",
                        },
                    }
                ],
            }
        }
