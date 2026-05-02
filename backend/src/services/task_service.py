"""
Task Service for business logic.

Provides business logic for task operations including validation,
ownership enforcement, and error handling.
"""

import logging
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..models.task import Task, TaskCreate, TaskUpdate
from ..repositories.task_repository import TaskRepository

logger = logging.getLogger(__name__)


class TaskNotFoundError(Exception):
    """
    Exception raised when a task is not found.

    Used to signal that a requested task doesn't exist or
    doesn't belong to the specified user.
    """

    def __init__(self, task_id: UUID):
        self.task_id = task_id
        super().__init__(f"Task not found: {task_id}")


class TaskValidationError(Exception):
    """
    Exception raised when task validation fails.

    Used to signal that task data doesn't meet business requirements.
    """

    def __init__(self, message: str, field: Optional[str] = None):
        self.message = message
        self.field = field
        super().__init__(message)


class TaskService:
    """
    Service for Task business logic.

    Handles validation, ownership enforcement, and coordination
    between routes and repositories.

    Attributes:
        repository: TaskRepository for database operations.
    """

    # Validation constants
    TITLE_MIN_LENGTH = 1
    TITLE_MAX_LENGTH = 200
    DESCRIPTION_MAX_LENGTH = 2000

    def __init__(self, session: AsyncSession):
        """
        Initialize the TaskService with a database session.

        Args:
            session: Async SQLAlchemy session for database operations.
        """
        self.repository = TaskRepository(session)

    def _validate_title(self, title: str) -> None:
        """
        Validate task title according to business rules.

        Args:
            title: The title to validate.

        Raises:
            TaskValidationError: If title doesn't meet requirements.
        """
        if not title or not title.strip():
            raise TaskValidationError(
                "Title cannot be empty or whitespace only",
                field="title",
            )
        if len(title) > self.TITLE_MAX_LENGTH:
            raise TaskValidationError(
                f"Title must not exceed {self.TITLE_MAX_LENGTH} characters",
                field="title",
            )

    def _validate_description(self, description: Optional[str]) -> None:
        """
        Validate task description according to business rules.

        Args:
            description: The description to validate.

        Raises:
            TaskValidationError: If description doesn't meet requirements.
        """
        if description is not None and len(description) > self.DESCRIPTION_MAX_LENGTH:
            raise TaskValidationError(
                f"Description must not exceed {self.DESCRIPTION_MAX_LENGTH} characters",
                field="description",
            )

    async def create_task(self, task_data: TaskCreate, user_id: UUID) -> Task:
        """
        Create a new task for a user.

        Validates the task data and creates a new task in the database.
        Title validation ensures non-empty, max 200 characters.

        Args:
            task_data: Validated task creation data from Pydantic schema.
            user_id: UUID of the user creating the task.

        Returns:
            Task: The newly created task.

        Raises:
            TaskValidationError: If task data fails validation.
        """
        # Validate title (T018 requirement)
        self._validate_title(task_data.title)
        
        # Validate description if provided
        self._validate_description(task_data.description)

        logger.info("Creating task for user_id=%s", user_id)
        task = await self.repository.create(task_data, user_id)
        return task

    async def get_tasks(self, user_id: UUID) -> list[Task]:
        """
        Get all tasks for a user.

        Args:
            user_id: UUID of the user whose tasks to retrieve.

        Returns:
            list[Task]: List of tasks belonging to the user.
        """
        logger.debug("Getting all tasks for user_id=%s", user_id)
        tasks = await self.repository.get_by_user(user_id)
        return tasks

    async def get_task(self, task_id: UUID, user_id: UUID) -> Task:
        """
        Get a specific task by id.

        Args:
            task_id: UUID of the task to retrieve.
            user_id: UUID of the owning user (for ownership verification).

        Returns:
            Task: The requested task.

        Raises:
            TaskNotFoundError: If task doesn't exist or doesn't belong to user.
        """
        logger.debug("Getting task: id=%s, user_id=%s", task_id, user_id)
        task = await self.repository.get_by_id(task_id, user_id)
        
        if task is None:
            logger.warning("Task not found: id=%s, user_id=%s", task_id, user_id)
            raise TaskNotFoundError(task_id)
        
        return task

    async def update_task(
        self,
        task_id: UUID,
        user_id: UUID,
        task_data: TaskUpdate,
    ) -> Task:
        """
        Update an existing task.

        Validates the update data and updates the task in the database.
        Title validation ensures non-empty, max 200 characters if provided.

        Args:
            task_id: UUID of the task to update.
            user_id: UUID of the owning user (for ownership verification).
            task_data: Validated task update data from Pydantic schema.

        Returns:
            Task: The updated task.

        Raises:
            TaskNotFoundError: If task doesn't exist or doesn't belong to user.
            TaskValidationError: If update data fails validation.
        """
        # Validate title if provided
        if task_data.title is not None:
            self._validate_title(task_data.title)
        
        # Validate description if provided
        if task_data.description is not None:
            self._validate_description(task_data.description)

        logger.info("Updating task: id=%s, user_id=%s", task_id, user_id)
        task = await self.repository.update(task_id, user_id, task_data)
        
        if task is None:
            logger.warning("Task not found for update: id=%s, user_id=%s", task_id, user_id)
            raise TaskNotFoundError(task_id)
        
        return task

    async def delete_task(self, task_id: UUID, user_id: UUID) -> None:
        """
        Delete a task.

        Args:
            task_id: UUID of the task to delete.
            user_id: UUID of the owning user (for ownership verification).

        Raises:
            TaskNotFoundError: If task doesn't exist or doesn't belong to user.
        """
        logger.info("Deleting task: id=%s, user_id=%s", task_id, user_id)
        deleted = await self.repository.delete(task_id, user_id)

        if not deleted:
            logger.warning("Task not found for deletion: id=%s, user_id=%s", task_id, user_id)
            raise TaskNotFoundError(task_id)

    async def toggle_task_completion(self, task_id: UUID, user_id: UUID) -> Task:
        """
        Toggle a task's completion status.

        Flips the completed field from True to False or False to True.
        Validates ownership by requiring user_id.

        Args:
            task_id: UUID of the task to toggle.
            user_id: UUID of the owning user (for ownership verification).

        Returns:
            Task: The updated task with toggled completion status.

        Raises:
            TaskNotFoundError: If task doesn't exist or doesn't belong to user.
        """
        logger.info("Toggling task completion: id=%s, user_id=%s", task_id, user_id)
        task = await self.repository.toggle_completion(task_id, user_id)

        if task is None:
            logger.warning("Task not found for toggle: id=%s, user_id=%s", task_id, user_id)
            raise TaskNotFoundError(task_id)

        return task
