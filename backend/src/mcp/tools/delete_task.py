"""
MCP Tool: delete_task

Deletes a task via the existing TaskRepository.
"""

import logging
from uuid import UUID

from ...repositories.task_repository import TaskRepository

logger = logging.getLogger(__name__)


async def delete_task(
    session,
    user_id: str,
    task_id: str,
) -> dict:
    """
    Delete a task.

    Args:
        session: Async database session.
        user_id: UUID string of the authenticated user.
        task_id: UUID string of the task to delete.

    Returns:
        dict: Result with success status.
    """
    user_uuid = UUID(user_id)
    task_uuid = UUID(task_id)
    repo = TaskRepository(session)

    deleted = await repo.delete(task_uuid, user_uuid)

    if not deleted:
        return {
            "success": False,
            "error": f"Task not found or does not belong to user: {task_id}",
        }

    result = {
        "success": True,
        "task_id": task_id,
    }
    logger.info("delete_task succeeded: task_id=%s, user_id=%s", task_id, user_id)
    return result
