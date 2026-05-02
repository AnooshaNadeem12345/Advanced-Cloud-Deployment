"""
Task Repository for database operations.

Provides data access methods for Task entities.
All queries are filtered by user_id to enforce user ownership (Constitution Principle V).
"""

import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel

from ..models.task import Task, TaskCreate, TaskUpdate

logger = logging.getLogger(__name__)


class TaskRepository:
    """
    Repository for Task database operations.

    All methods enforce user ownership by filtering queries by user_id.
    This prevents unauthorized access to tasks belonging to other users.

    Attributes:
        session: Async database session for executing queries.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize the TaskRepository with a database session.

        Args:
            session: Async SQLAlchemy session for database operations.
        """
        self.session = session

    async def create(self, task_data: TaskCreate, user_id: UUID) -> Task:
        """
        Create a new task for a specific user.

        Args:
            task_data: Validated task creation data.
            user_id: UUID of the owning user.

        Returns:
            Task: The newly created task with generated id and timestamps.
        """
        task = Task(
            user_id=user_id,
            title=task_data.title,
            description=task_data.description,
            completed=False,
        )
        self.session.add(task)
        await self.session.flush()  # Get the generated id
        await self.session.refresh(task)
        logger.info("Task created: id=%s, user_id=%s", task.id, user_id)
        return task

    async def get_by_user(self, user_id: UUID) -> list[Task]:
        """
        Get all tasks for a specific user.

        Args:
            user_id: UUID of the user whose tasks to retrieve.

        Returns:
            list[Task]: List of tasks belonging to the user.
        """
        query = select(Task).where(Task.user_id == user_id).order_by(Task.created_at.desc())
        result = await self.session.execute(query)
        tasks = result.scalars().all()
        logger.debug("Retrieved %d tasks for user_id=%s", len(tasks), user_id)
        return list(tasks)

    async def get_by_id(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Get a specific task by id, filtered by user_id.

        This method enforces user ownership by requiring both task_id and user_id.
        Returns None if the task doesn't exist or doesn't belong to the user.

        Args:
            task_id: UUID of the task to retrieve.
            user_id: UUID of the owning user (for ownership verification).

        Returns:
            Optional[Task]: The task if found and owned by user, None otherwise.
        """
        query = select(Task).where(
            Task.id == task_id,
            Task.user_id == user_id,  # Enforce user ownership
        )
        result = await self.session.execute(query)
        task = result.scalar_one_or_none()
        if task:
            logger.debug("Retrieved task: id=%s, user_id=%s", task_id, user_id)
        else:
            logger.debug("Task not found: id=%s, user_id=%s", task_id, user_id)
        return task

    async def update(
        self,
        task_id: UUID,
        user_id: UUID,
        task_data: TaskUpdate,
    ) -> Optional[Task]:
        """
        Update a task, filtered by user_id.

        Only updates fields that are provided in task_data.
        Returns None if the task doesn't exist or doesn't belong to the user.

        Args:
            task_id: UUID of the task to update.
            user_id: UUID of the owning user (for ownership verification).
            task_data: Validated task update data.

        Returns:
            Optional[Task]: The updated task if found, None otherwise.
        """
        # Build update values dynamically from provided fields
        update_values = {}
        if task_data.title is not None:
            update_values["title"] = task_data.title
        if task_data.description is not None:
            update_values["description"] = task_data.description
        if task_data.completed is not None:
            update_values["completed"] = task_data.completed

        if not update_values:
            # No fields to update, just return the existing task
            return await self.get_by_id(task_id, user_id)

        # Execute update with user_id filter for ownership enforcement
        stmt = (
            update(Task)
            .where(Task.id == task_id, Task.user_id == user_id)
            .values(**update_values)
            .returning(Task)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        updated_task = result.scalar_one_or_none()
        
        if updated_task:
            logger.info("Task updated: id=%s, user_id=%s", task_id, user_id)
        else:
            logger.debug("Task not found for update: id=%s, user_id=%s", task_id, user_id)
        
        return updated_task

    async def delete(self, task_id: UUID, user_id: UUID) -> bool:
        """
        Delete a task, filtered by user_id.

        Returns False if the task doesn't exist or doesn't belong to the user.

        Args:
            task_id: UUID of the task to delete.
            user_id: UUID of the owning user (for ownership verification).

        Returns:
            bool: True if task was deleted, False if not found.
        """
        stmt = delete(Task).where(
            Task.id == task_id,
            Task.user_id == user_id,  # Enforce user ownership
        )
        result = await self.session.execute(stmt)
        await self.session.flush()

        deleted_count = result.rowcount
        if deleted_count > 0:
            logger.info("Task deleted: id=%s, user_id=%s", task_id, user_id)
            return True
        else:
            logger.debug("Task not found for deletion: id=%s, user_id=%s", task_id, user_id)
            return False

    async def toggle_completion(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Toggle a task's completion status, filtered by user_id.

        Flips the completed field from True to False or False to True.
        Returns None if the task doesn't exist or doesn't belong to the user.

        Args:
            task_id: UUID of the task to toggle.
            user_id: UUID of the owning user (for ownership verification).

        Returns:
            Optional[Task]: The updated task if found, None otherwise.
        """
        # First, get the current task to know its completion status
        current_task = await self.get_by_id(task_id, user_id)
        if current_task is None:
            logger.debug("Task not found for toggle: id=%s, user_id=%s", task_id, user_id)
            return None

        # Toggle the completed status
        new_completed_status = not current_task.completed

        # Execute update with user_id filter for ownership enforcement
        stmt = (
            update(Task)
            .where(Task.id == task_id, Task.user_id == user_id)
            .values(completed=new_completed_status)
            .returning(Task)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        toggled_task = result.scalar_one_or_none()

        if toggled_task:
            logger.info(
                "Task completion toggled: id=%s, user_id=%s, completed=%s",
                task_id,
                user_id,
                toggled_task.completed,
            )
        else:
            logger.debug("Task not found for toggle: id=%s, user_id=%s", task_id, user_id)

        return toggled_task

    async def get_by_due_date_range(
        self,
        user_id: UUID,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> list[Task]:
        """
        Get tasks with due dates within a specific range.

        Args:
            user_id: UUID of the user whose tasks to retrieve
            start_date: Optional start of date range (inclusive)
            end_date: Optional end of date range (exclusive)

        Returns:
            list[Task]: List of tasks with due dates in the range
        """
        query = select(Task).where(Task.user_id == user_id)

        if start_date:
            query = query.where(Task.due_date >= start_date)
        if end_date:
            query = query.where(Task.due_date < end_date)

        query = query.order_by(Task.due_date)
        result = await self.session.execute(query)
        tasks = result.scalars().all()
        logger.debug("Retrieved %d tasks with due dates for user_id=%s", len(tasks), user_id)
        return list(tasks)

    async def get_overdue_tasks(self, user_id: UUID) -> list[Task]:
        """
        Get all overdue tasks for a user.

        Args:
            user_id: UUID of the user whose tasks to retrieve

        Returns:
            list[Task]: List of overdue incomplete tasks
        """
        now = datetime.utcnow()
        query = select(Task).where(
            Task.user_id == user_id,
            Task.completed == False,
            Task.due_date < now,
        ).order_by(Task.due_date)
        result = await self.session.execute(query)
        tasks = result.scalars().all()
        logger.debug("Retrieved %d overdue tasks for user_id=%s", len(tasks), user_id)
        return list(tasks)

    async def update_due_date(
        self,
        task_id: UUID,
        user_id: UUID,
        due_date: Optional[datetime]
    ) -> Optional[Task]:
        """
        Update a task's due date.

        Args:
            task_id: UUID of the task to update
            user_id: UUID of the owning user
            due_date: New due date (None to remove)

        Returns:
            Optional[Task]: Updated task if found, None otherwise
        """
        stmt = (
            update(Task)
            .where(Task.id == task_id, Task.user_id == user_id)
            .values(due_date=due_date, version=Task.version + 1)
            .returning(Task)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        updated_task = result.scalar_one_or_none()

        if updated_task:
            logger.info("Task due date updated: id=%s, user_id=%s, due_date=%s", task_id, user_id, due_date)
        return updated_task
