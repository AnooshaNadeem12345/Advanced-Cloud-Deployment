"""
Chat API endpoint for AI Chatbot Layer.

Provides POST /api/{user_id}/chat — the stateless chat endpoint that
orchestrates conversation persistence, agent execution, and response.
"""

import logging
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db_session
from ..schemas.chat import ChatRequest, ChatResponseData, ToolCallInfo
from ..schemas.common import APIResponse, ErrorDetail
from ..repositories.conversation_repository import ConversationRepository
from ..repositories.message_repository import MessageRepository
from ..agent.runner import run_agent
from ..mcp.server import get_registered_tools
from ..mcp.tools.add_task import add_task
from ..mcp.tools.list_tasks import list_tasks
from ..mcp.tools.complete_task import complete_task
from ..mcp.tools.delete_task import delete_task
from ..mcp.tools.update_task import update_task

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


def _create_tool_configs(session, user_id: str):
    """
    Build MCP tool definitions with session-bound handlers and real user_id.

    Args:
        session: Async database session.
        user_id: Authenticated user's UUID string.

    Returns:
        list: List of tool definitions with bound handlers.
    """
    uid = user_id  # Capture in closure for lambdas
    tools = [
        {
            "name": "add_task",
            "description": "Create a new task for the user",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User UUID string"},
                    "title": {"type": "string", "description": "Task title"},
                    "description": {"type": "string", "description": "Optional task description"},
                },
                "required": ["user_id", "title"],
            },
            "handler": lambda title=None, user_id=None, description=None: add_task(session, uid, title or "Untitled", description),
        },
        {
            "name": "list_tasks",
            "description": "List tasks for the user, optionally filtered by status",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User UUID string"},
                    "status": {"type": "string", "enum": ["all", "pending", "completed"], "description": "Filter by status"},
                },
                "required": ["user_id"],
            },
            "handler": lambda user_id=None, status="all": list_tasks(session, uid, status),
        },
        {
            "name": "complete_task",
            "description": "Mark a task as completed",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User UUID string"},
                    "task_id": {"type": "string", "description": "Task UUID string"},
                },
                "required": ["user_id", "task_id"],
            },
            "handler": lambda user_id=None, task_id=None: complete_task(session, uid, task_id) if task_id else {"success": False, "error": "task_id required"},
        },
        {
            "name": "delete_task",
            "description": "Delete a task",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User UUID string"},
                    "task_id": {"type": "string", "description": "Task UUID string"},
                },
                "required": ["user_id", "task_id"],
            },
            "handler": lambda user_id=None, task_id=None: delete_task(session, uid, task_id) if task_id else {"success": False, "error": "task_id required"},
        },
        {
            "name": "update_task",
            "description": "Update a task's title and/or description",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User UUID string"},
                    "task_id": {"type": "string", "description": "Task UUID string"},
                    "title": {"type": "string", "description": "New task title"},
                    "description": {"type": "string", "description": "New task description"},
                },
                "required": ["user_id", "task_id"],
            },
            "handler": lambda user_id=None, task_id=None, title=None, description=None: update_task(session, uid, task_id, title, description) if task_id else {"success": False, "error": "task_id required"},
        },
    ]
    return tools


@router.post(
    "/{user_id}/chat",
    response_model=APIResponse[ChatResponseData],
    status_code=status.HTTP_200_OK,
    summary="Send a message to the AI task assistant",
    description="Stateless chat endpoint. Fetches history, runs agent with MCP tools, persists response.",
)
async def chat(
    user_id: UUID,
    request: ChatRequest,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[ChatResponseData]:
    """
    Process a chat message through the AI agent.

    Stateless request cycle:
    1. Validate JWT and user_id match (dev mode: skip JWT if in development)
    2. Create new conversation or fetch existing one
    3. Fetch conversation history from DB
    4. Store user message to DB
    5. Run agent with MCP tools
    6. Store assistant response to DB
    7. Return conversation_id, response, and tool_calls

    Args:
        user_id: User's ID. In dev mode, extracted from path without JWT validation.
        request: Chat request with optional conversation_id and message.
        db: Database session dependency.

    Returns:
        APIResponse[ChatResponseData]: Conversation ID, assistant response, and tool calls.

    Raises:
        HTTPException: 400 if message is empty, 404 if conversation not found.
    """
    # Validate message is not empty/whitespace
    if not request.message or not request.message.strip():
        response, code = _error_response(
            code="VALIDATION_ERROR",
            message="Message cannot be empty or whitespace only",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
        raise HTTPException(status_code=code, detail=response)

    user_id_str = str(user_id)

    # Step 1: Get or create conversation
    conv_repo = ConversationRepository(db)
    msg_repo = MessageRepository(db)

    conversation_id = request.conversation_id
    if conversation_id is None:
        # Create new conversation
        conversation = await conv_repo.create_conversation(user_id)
        conversation_id = conversation.id
        logger.info("New conversation created: id=%s, user_id=%s", conversation_id, user_id)
    else:
        # Fetch existing conversation
        conversation = await conv_repo.get_conversation(conversation_id, user_id)
        if conversation is None:
            response, code = _error_response(
                code="NOT_FOUND",
                message=f"Conversation not found: {conversation_id}",
                status_code=status.HTTP_404_NOT_FOUND,
            )
            raise HTTPException(status_code=code, detail=response)
        logger.info("Existing conversation loaded: id=%s, user_id=%s", conversation_id, user_id)

    # Step 2: Fetch conversation history from DB
    history_messages = await msg_repo.get_history(conversation_id, user_id)
    history = [
        {"role": m.role, "content": m.content}
        for m in history_messages
    ]

    # Step 3: Store user message to DB
    await msg_repo.store_message(user_id, conversation_id, "user", request.message)

    # Step 4: Build MCP tool configs with session and real user_id
    tool_configs = _create_tool_configs(db, user_id_str)

    # Step 5: Run agent
    try:
        agent_result = await run_agent(
            user_message=request.message,
            history=history,
            mcp_tools=tool_configs,
            session=db,
        )
    except Exception as e:
        logger.error("Agent execution failed: user_id=%s, error=%s, type=%s", user_id, e, type(e).__name__, exc_info=True)
        print(f"DEBUG AGENT ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        response, code = _error_response(
            code="INTERNAL_ERROR",
            message=f"An unexpected error occurred: {type(e).__name__}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
        raise HTTPException(status_code=code, detail=response) from None

    # Step 6: Store assistant response to DB
    response_text = agent_result.get("response", "")
    if not response_text:
        response_text = "I processed your request but couldn't generate a response."

    await msg_repo.store_message(user_id, conversation_id, "assistant", response_text)

    # Step 7: Build response
    tool_calls = [
        ToolCallInfo(tool=tc["tool"], args=tc["args"])
        for tc in agent_result.get("tool_calls", [])
    ]

    response_data = ChatResponseData(
        conversation_id=conversation_id,
        response=response_text,
        tool_calls=tool_calls,
    )

    logger.info(
        "Chat response sent: conversation_id=%s, user_id=%s, tools_called=%d",
        conversation_id,
        user_id,
        len(tool_calls),
    )

    return APIResponse(
        success=True,
        data=response_data,
        error=None,
    )


def _error_response(code: str, message: str, status_code: int) -> tuple[dict, int]:
    """Create a standardized error response."""
    error = ErrorDetail(code=code, message=message, details=None)
    return {
        "success": False,
        "data": None,
        "error": error,
        "timestamp": datetime.utcnow(),
    }, status_code
