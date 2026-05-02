"""
MCP Tool: update_task

Updates a task's title and/or description via the existing TaskRepository.
"""

import logging
from typing import Optional
from uuid import UUID

from ...repositories.task_repository import TaskRepository
from ...models.task import TaskUpdate

logger = logging.getLogger(__name__)


async def update_task(
    session,
    user_id: str,
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
) -> dict:
    """
    Update a task's title and/or description.

    Args:
        session: Async database session.
        user_id: UUID string of the authenticated user.
        task_id: UUID string of the task to update.
        title: New task title (optional).
        description: New task description (optional).

    Returns:
        dict: Result with success status and updated fields.
    """
    user_uuid = UUID(user_id)
    task_uuid = UUID(task_id)
    repo = TaskRepository(session)
    task_data = TaskUpdate(title=title, description=description)

    task = await repo.update(task_uuid, user_uuid, task_data)

    if task is None:
        return {
            "success": False,
            "error": f"Task not found or does not belong to user: {task_id}",
        }

    updated_fields = []
    if title is not None:
        updated_fields.append("title")
    if description is not None:
        updated_fields.append("description")

    result = {
        "success": True,
        "task_id": str(task.id),
        "title": task.title,
        "description": task.description,
        "updated_fields": updated_fields,
    }
    logger.info("update_task succeeded: task_id=%s, user_id=%s", task_id, user_id)
    return result
