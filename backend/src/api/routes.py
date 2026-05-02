"""
Task API routes.

Provides RESTful endpoints for task CRUD operations.
All endpoints enforce user ownership and return standardized responses.
"""

import logging
from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db_session
from ..api.deps import require_user_id_match, CurrentUserId
from ..schemas.tasks import TaskCreate, TaskUpdate, TaskResponse
from ..schemas.common import APIResponse, ErrorDetail
from ..services.task_service import TaskService, TaskNotFoundError, TaskValidationError

logger = logging.getLogger(__name__)

# Router for task-related endpoints
router = APIRouter(prefix="/api", tags=["tasks"])


def _create_error_response(
    code: str,
    message: str,
    status_code: int,
    details: dict | None = None,
) -> tuple[dict, int]:
    """
    Create a standardized error response.

    Args:
        code: Machine-readable error code.
        message: Human-readable error message.
        status_code: HTTP status code.
        details: Optional additional error details.

    Returns:
        tuple: (response_dict, status_code) for FastAPI response.
    """
    error = ErrorDetail(code=code, message=message, details=details)
    response = {
        "success": False,
        "data": None,
        "error": error,
        "timestamp": datetime.utcnow(),
    }
    return response, status_code


@router.post(
    "/{user_id}/tasks",
    response_model=APIResponse[TaskResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task for the authenticated user.",
)
async def create_task(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[TaskResponse]:
    """
    Create a new task.

    Creates a new task with the provided title and optional description.
    The task is automatically associated with the authenticated user.

    Args:
        user_id: Authenticated user's ID (validated from token).
        task_data: Task creation data from request body.
        db: Database session dependency.

    Returns:
        APIResponse[TaskResponse]: The newly created task.

    Raises:
        HTTPException: 400 if validation fails.
    """
    try:
        service = TaskService(db)
        task = await service.create_task(task_data, user_id)
        
        return APIResponse(
            success=True,
            data=TaskResponse.model_validate(task),
            error=None,
        )
    except TaskValidationError as e:
        logger.warning("Task validation failed: %s", e.message)
        response, status_code = _create_error_response(
            code="VALIDATION_ERROR",
            message=e.message,
            status_code=status.HTTP_400_BAD_REQUEST,
            details={"field": e.field} if e.field else None,
        )
        raise HTTPException(status_code=status_code, detail=response) from None


@router.get(
    "/{user_id}/tasks",
    response_model=APIResponse[list[TaskResponse]],
    status_code=status.HTTP_200_OK,
    summary="Get all tasks",
    description="Retrieve all tasks for the authenticated user.",
)
async def get_tasks(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[list[TaskResponse]]:
    """
    Get all tasks for a user.

    Retrieves all tasks belonging to the authenticated user.
    Tasks are returned in descending order by creation date.

    Args:
        user_id: Authenticated user's ID (validated from token).
        db: Database session dependency.

    Returns:
        APIResponse[list[TaskResponse]]: List of user's tasks.
    """
    service = TaskService(db)
    tasks = await service.get_tasks(user_id)
    
    return APIResponse(
        success=True,
        data=[TaskResponse.model_validate(task) for task in tasks],
        error=None,
    )


@router.get(
    "/{user_id}/tasks/{task_id}",
    response_model=APIResponse[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Get a specific task",
    description="Retrieve a specific task by ID for the authenticated user.",
)
async def get_task(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[TaskResponse]:
    """
    Get a specific task by ID.

    Retrieves a single task by its ID. The task must belong to the
    authenticated user.

    Args:
        user_id: Authenticated user's ID (validated from token).
        task_id: UUID of the task to retrieve.
        db: Database session dependency.

    Returns:
        APIResponse[TaskResponse]: The requested task.

    Raises:
        HTTPException: 404 if task not found.
    """
    try:
        service = TaskService(db)
        task = await service.get_task(task_id, user_id)
        
        return APIResponse(
            success=True,
            data=TaskResponse.model_validate(task),
            error=None,
        )
    except TaskNotFoundError:
        response, status_code = _create_error_response(
            code="NOT_FOUND",
            message=f"Task not found: {task_id}",
            status_code=status.HTTP_404_NOT_FOUND,
        )
        raise HTTPException(status_code=status_code, detail=response) from None


@router.put(
    "/{user_id}/tasks/{task_id}",
    response_model=APIResponse[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Update a task",
    description="Update an existing task for the authenticated user.",
)
async def update_task(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[TaskResponse]:
    """
    Update an existing task.

    Updates the specified fields of a task. Only provided fields
    will be updated. The task must belong to the authenticated user.

    Args:
        user_id: Authenticated user's ID (validated from token).
        task_id: UUID of the task to update.
        task_data: Task update data from request body.
        db: Database session dependency.

    Returns:
        APIResponse[TaskResponse]: The updated task.

    Raises:
        HTTPException: 404 if task not found, 400 if validation fails.
    """
    try:
        service = TaskService(db)
        task = await service.update_task(task_id, user_id, task_data)
        
        return APIResponse(
            success=True,
            data=TaskResponse.model_validate(task),
            error=None,
        )
    except TaskNotFoundError:
        response, status_code = _create_error_response(
            code="NOT_FOUND",
            message=f"Task not found: {task_id}",
            status_code=status.HTTP_404_NOT_FOUND,
        )
        raise HTTPException(status_code=status_code, detail=response) from None
    except TaskValidationError as e:
        logger.warning("Task validation failed: %s", e.message)
        response, status_code = _create_error_response(
            code="VALIDATION_ERROR",
            message=e.message,
            status_code=status.HTTP_400_BAD_REQUEST,
            details={"field": e.field} if e.field else None,
        )
        raise HTTPException(status_code=status_code, detail=response) from None


@router.delete(
    "/{user_id}/tasks/{task_id}",
    response_model=APIResponse[None],
    status_code=status.HTTP_200_OK,
    summary="Delete a task",
    description="Delete an existing task for the authenticated user.",
)
async def delete_task(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[None]:
    """
    Delete a task.

    Permanently deletes a task. The task must belong to the
    authenticated user.

    Args:
        user_id: Authenticated user's ID (validated from token).
        task_id: UUID of the task to delete.
        db: Database session dependency.

    Returns:
        APIResponse[None]: Success confirmation.

    Raises:
        HTTPException: 404 if task not found.
    """
    try:
        service = TaskService(db)
        await service.delete_task(task_id, user_id)

        return APIResponse(
            success=True,
            data=None,
            error=None,
        )
    except TaskNotFoundError:
        response, status_code = _create_error_response(
            code="NOT_FOUND",
            message=f"Task not found: {task_id}",
            status_code=status.HTTP_404_NOT_FOUND,
        )
        raise HTTPException(status_code=status_code, detail=response) from None


@router.patch(
    "/{user_id}/tasks/{task_id}/complete",
    response_model=APIResponse[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Toggle task completion",
    description="Toggle a task's completion status (completed ↔ incomplete).",
)
async def toggle_task_completion(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[TaskResponse]:
    """
    Toggle task completion status.

    Flips the task's completed status from True to False or False to True.
    The task must belong to the authenticated user.

    Args:
        user_id: Authenticated user's ID (validated from token).
        task_id: UUID of the task to toggle.
        db: Database session dependency.

    Returns:
        APIResponse[TaskResponse]: The updated task with new completion status.

    Raises:
        HTTPException: 404 if task not found.
    """
    try:
        service = TaskService(db)
        task = await service.toggle_task_completion(task_id, user_id)

        return APIResponse(
            success=True,
            data=TaskResponse.model_validate(task),
            error=None,
        )
    except TaskNotFoundError:
        response, status_code = _create_error_response(
            code="NOT_FOUND",
            message=f"Task not found: {task_id}",
            status_code=status.HTTP_404_NOT_FOUND,
        )
        raise HTTPException(status_code=status_code, detail=response) from None


@router.patch(
    "/{user_id}/tasks/{task_id}/due-date",
    response_model=APIResponse[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Set or update task due date",
    description="Set or update the due date for a task. Pass null to remove the due date.",
)
async def update_task_due_date(
    user_id: Annotated[UUID, Depends(require_user_id_match("user_id"))],
    task_id: UUID,
    due_date: datetime | None,
    db: AsyncSession = Depends(get_db_session),
) -> APIResponse[TaskResponse]:
    """
    Set or update a task's due date.

    Args:
        user_id: Authenticated user's ID
        task_id: UUID of the task
        due_date: New due date (null to remove)
        db: Database session

    Returns:
        APIResponse[TaskResponse]: The updated task

    Raises:
        HTTPException: 404 if task not found
    """
    try:
        from ..repositories.task_repository import TaskRepository
        from ..services.reminder_service import ReminderService

        task_repo = TaskRepository(db)
        task = await task_repo.update_due_date(task_id, user_id, due_date)

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # If due date was updated and task has reminders, recalculate them
        if due_date:
            reminder_service = ReminderService(db)
            await reminder_service.recalculate_reminders_for_task(
                task_id, user_id, due_date
            )

        await db.commit()
        logger.info("Task due date updated: id=%s, due_date=%s", task_id, due_date)

        return APIResponse(
            success=True,
            data=TaskResponse.model_validate(task),
            error=None,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update due date: %s", e)
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update due date"
        )
