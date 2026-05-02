"""
MCP Tool: add_task

Creates a new task for the authenticated user via the existing TaskRepository.
"""

import logging
from typing import Optional
from uuid import UUID

from ...repositories.task_repository import TaskRepository
from ...models.task import TaskCreate

logger = logging.getLogger(__name__)


async def add_task(
    session,
    user_id: str,
    title: str,
    description: Optional[str] = None,
) -> dict:
    """
    Create a new task for the user.

    Args:
        session: Async database session.
        user_id: UUID string of the authenticated user.
        title: Task title (required).
        description: Optional task description.

    Returns:
        dict: Result with success status and task details.
    """
    user_uuid = UUID(user_id)
    repo = TaskRepository(session)
    task_data = TaskCreate(title=title, description=description)
    task = await repo.create(task_data, user_uuid)

    result = {
        "success": True,
        "task_id": str(task.id),
        "title": task.title,
        "description": task.description,
        "completed": task.completed,
    }
    logger.info("add_task succeeded: task_id=%s, user_id=%s", task.id, user_id)
    return result
