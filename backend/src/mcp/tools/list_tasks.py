"""
MCP Tool: list_tasks

Lists tasks for the authenticated user, optionally filtered by status.
"""

import logging
from typing import Optional
from uuid import UUID

from ...repositories.task_repository import TaskRepository

logger = logging.getLogger(__name__)


async def list_tasks(
    session,
    user_id: str,
    status: Optional[str] = "all",
) -> dict:
    """
    List tasks for the user, optionally filtered by status.

    Args:
        session: Async database session.
        user_id: UUID string of the authenticated user.
        status: Filter — "all", "pending", or "completed". Defaults to "all".

    Returns:
        dict: Result with success status and list of tasks.
    """
    user_uuid = UUID(user_id)
    repo = TaskRepository(session)
    tasks = await repo.get_by_user(user_uuid)

    # Filter by status if requested
    if status == "pending":
        tasks = [t for t in tasks if not t.completed]
    elif status == "completed":
        tasks = [t for t in tasks if t.completed]

    task_list = [
        {
            "id": str(t.id),
            "title": t.title,
            "description": t.description,
            "completed": t.completed,
            "created_at": t.created_at.isoformat(),
        }
        for t in tasks
    ]

    result = {
        "success": True,
        "tasks": task_list,
        "count": len(task_list),
        "filter": status,
    }
    logger.info("list_tasks succeeded: user_id=%s, status=%s, count=%d", user_id, status, len(task_list))
    return result
