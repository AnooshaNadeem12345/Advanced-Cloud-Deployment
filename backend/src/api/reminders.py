"""
Reminder API routes.

Provides RESTful endpoints for reminder management.
"""

import logging
from datetime import datetime, timedelta
from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db_session
from ..api.deps import require_user_id_match
from ..schemas.common import APIResponse, ErrorDetail
from ..models.reminder import ReminderCreate, ReminderResponse
from ..services.reminder_service import ReminderService
from ..repositories.task_repository import TaskRepository

logger = logging.getLogger(__name__)

# Router for reminder-related endpoints
router = APIRouter(prefix="/api", tags=["reminders"])


@router.post(
    "/{user_id}/tasks/{task_id}/reminders",
    response_model=APIResponse[ReminderResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Add a reminder to a task",
    description="Create a new reminder for a task with a specific offset from the due date.",
)
async def create_reminder(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    reminder_data: ReminderCreate,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[ReminderResponse]:
    """
    Add a reminder to a task.

    Args:
        user_id: Authenticated user's ID
        task_id: UUID of the task
        reminder_data: Reminder configuration
        db: Database session

    Returns:
        APIResponse[ReminderResponse]: The created reminder

    Raises:
        HTTPException: 404 if task not found, 400 if validation fails
    """
    try:
        # Get the task to verify ownership and get due date
        task_repo = TaskRepository(db)
        task = await task_repo.get_by_id(task_id, user_id)

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        if not task.due_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task must have a due date to add reminders"
            )

        # Create reminder
        reminder_service = ReminderService(db)
        reminder, error = await reminder_service.create_reminder(
            task_id=task_id,
            user_id=user_id,
            due_date=task.due_date,
            reminder_data=reminder_data
        )

        if error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error
            )

        await db.commit()
        logger.info("Reminder created: id=%s, task_id=%s", reminder.id, task_id)

        return APIResponse(
            success=True,
            data=ReminderResponse.model_validate(reminder),
            error=None,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to create reminder: %s", e)
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create reminder"
        )


@router.get(
    "/{user_id}/tasks/{task_id}/reminders",
    response_model=APIResponse[List[ReminderResponse]],
    summary="Get reminders for a task",
    description="Retrieve all reminders configured for a specific task.",
)
async def get_task_reminders(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[List[ReminderResponse]]:
    """
    Get all reminders for a task.

    Args:
        user_id: Authenticated user's ID
        task_id: UUID of the task
        db: Database session

    Returns:
        APIResponse[List[ReminderResponse]]: List of reminders
    """
    try:
        reminder_service = ReminderService(db)
        reminders = await reminder_service.get_reminders_for_task(task_id, user_id)

        return APIResponse(
            success=True,
            data=[ReminderResponse.model_validate(r) for r in reminders],
            error=None,
        )

    except Exception as e:
        logger.error("Failed to get reminders: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve reminders"
        )


@router.delete(
    "/{user_id}/tasks/{task_id}/reminders/{reminder_id}",
    response_model=APIResponse[dict],
    summary="Delete a reminder",
    description="Remove a reminder from a task.",
)
async def delete_reminder(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    reminder_id: UUID,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[dict]:
    """
    Delete a reminder.

    Args:
        user_id: Authenticated user's ID
        task_id: UUID of the task (for validation)
        reminder_id: UUID of the reminder to delete
        db: Database session

    Returns:
        APIResponse[dict]: Success confirmation

    Raises:
        HTTPException: 404 if reminder not found
    """
    try:
        reminder_service = ReminderService(db)
        deleted = await reminder_service.delete_reminder(reminder_id, user_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reminder not found"
            )

        await db.commit()
        logger.info("Reminder deleted: id=%s", reminder_id)

        return APIResponse(
            success=True,
            data={"message": "Reminder deleted successfully"},
            error=None,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to delete reminder: %s", e)
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete reminder"
        )


@router.patch(
    "/{user_id}/tasks/{task_id}/reminders/{reminder_id}/snooze",
    response_model=APIResponse[ReminderResponse],
    summary="Snooze a reminder",
    description="Snooze a reminder for a specified duration.",
)
async def snooze_reminder(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    reminder_id: UUID,
    snooze_minutes: int = 60,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[ReminderResponse]:
    """
    Snooze a reminder.

    Args:
        user_id: Authenticated user's ID
        task_id: UUID of the task (for validation)
        reminder_id: UUID of the reminder
        snooze_minutes: How many minutes to snooze (default: 60)
        db: Database session

    Returns:
        APIResponse[ReminderResponse]: Updated reminder

    Raises:
        HTTPException: 404 if reminder not found
    """
    try:
        reminder_service = ReminderService(db)
        reminder = await reminder_service.snooze_reminder(
            reminder_id=reminder_id,
            user_id=user_id,
            snooze_duration=timedelta(minutes=snooze_minutes)
        )

        if not reminder:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reminder not found"
            )

        await db.commit()
        logger.info("Reminder snoozed: id=%s, minutes=%d", reminder_id, snooze_minutes)

        return APIResponse(
            success=True,
            data=ReminderResponse.model_validate(reminder),
            error=None,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to snooze reminder: %s", e)
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to snooze reminder"
        )
