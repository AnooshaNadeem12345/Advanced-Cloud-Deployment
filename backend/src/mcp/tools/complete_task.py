"""
MCP Tool: complete_task

Marks a task as completed via the existing TaskRepository.
"""

import logging
from uuid import UUID

from ...repositories.task_repository import TaskRepository

logger = logging.getLogger(__name__)


async def complete_task(
    session,
    user_id: str,
    task_id: str,
) -> dict:
    """
    Mark a task as completed.

    Args:
        session: Async database session.
        user_id: UUID string of the authenticated user.
        task_id: UUID string of the task to complete.

    Returns:
        dict: Result with success status and task details.
    """
    user_uuid = UUID(user_id)
    task_uuid = UUID(task_id)
    repo = TaskRepository(session)

    try:
        task = await repo.toggle_completion(task_uuid, user_uuid)
    except Exception as e:
        logger.error("complete_task failed: user_id=%s, task_id=%s, error=%s", user_id, task_id, e)
        return {"success": False, "error": f"Failed to complete task: {str(e)}"}

    if task is None:
        return {
            "success": False,
            "error": f"Task not found or does not belong to user: {task_id}",
        }

    result = {
        "success": True,
        "task_id": str(task.id),
        "completed": task.completed,
    }
    logger.info("complete_task succeeded: task_id=%s, user_id=%s", task_id, user_id)
    return result
