"""
Reminder Repository for database operations.

Provides data access methods for Reminder entities.
All queries are filtered by user_id to enforce user ownership.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, List
from uuid import UUID

from sqlalchemy import select, update, delete, and_
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.reminder import Reminder, ReminderCreate, ReminderStatus

logger = logging.getLogger(__name__)


class ReminderRepository:
    """
    Repository for Reminder database operations.

    All methods enforce user ownership by filtering queries by user_id.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize the ReminderRepository with a database session.

        Args:
            session: Async SQLAlchemy session for database operations.
        """
        self.session = session

    async def create(
        self,
        task_id: UUID,
        user_id: UUID,
        reminder_data: ReminderCreate,
        reminder_time: datetime
    ) -> Reminder:
        """
        Create a new reminder for a task.

        Args:
            task_id: UUID of the associated task
            user_id: UUID of the owning user
            reminder_data: Validated reminder creation data
            reminder_time: Calculated absolute reminder time

        Returns:
            Reminder: The newly created reminder
        """
        reminder = Reminder(
            task_id=task_id,
            user_id=user_id,
            reminder_time=reminder_time,
            reminder_offset=reminder_data.reminder_offset,
            channels=reminder_data.channels,
            status=ReminderStatus.PENDING,
        )
        self.session.add(reminder)
        await self.session.flush()
        await self.session.refresh(reminder)
        logger.info("Reminder created: id=%s, task_id=%s, user_id=%s", reminder.id, task_id, user_id)
        return reminder

    async def get_by_task(self, task_id: UUID, user_id: UUID) -> List[Reminder]:
        """
        Get all reminders for a specific task.

        Args:
            task_id: UUID of the task
            user_id: UUID of the owning user (for ownership verification)

        Returns:
            List[Reminder]: List of reminders for the task
        """
        query = select(Reminder).where(
            Reminder.task_id == task_id,
            Reminder.user_id == user_id,
        ).order_by(Reminder.reminder_time)
        result = await self.session.execute(query)
        reminders = result.scalars().all()
        logger.debug("Retrieved %d reminders for task_id=%s", len(reminders), task_id)
        return list(reminders)

    async def get_by_id(self, reminder_id: UUID, user_id: UUID) -> Optional[Reminder]:
        """
        Get a specific reminder by id, filtered by user_id.

        Args:
            reminder_id: UUID of the reminder
            user_id: UUID of the owning user

        Returns:
            Optional[Reminder]: The reminder if found and owned by user, None otherwise
        """
        query = select(Reminder).where(
            Reminder.id == reminder_id,
            Reminder.user_id == user_id,
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_pending_reminders(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> List[Reminder]:
        """
        Get all pending reminders due within a time window.

        Used by background job to find reminders that need to be sent.

        Args:
            start_time: Start of time window (inclusive)
            end_time: End of time window (exclusive)

        Returns:
            List[Reminder]: List of pending reminders in the time window
        """
        query = select(Reminder).where(
            and_(
                Reminder.status == ReminderStatus.PENDING,
                Reminder.reminder_time >= start_time,
                Reminder.reminder_time < end_time,
            )
        ).order_by(Reminder.reminder_time)
        result = await self.session.execute(query)
        reminders = result.scalars().all()
        logger.debug("Found %d pending reminders between %s and %s", len(reminders), start_time, end_time)
        return list(reminders)

    async def update_status(
        self,
        reminder_id: UUID,
        status: ReminderStatus,
        snoozed_until: Optional[datetime] = None
    ) -> Optional[Reminder]:
        """
        Update reminder status.

        Args:
            reminder_id: UUID of the reminder
            status: New status
            snoozed_until: Optional snooze time (for snoozed status)

        Returns:
            Optional[Reminder]: Updated reminder if found, None otherwise
        """
        update_values = {"status": status}
        if snoozed_until:
            update_values["snoozed_until"] = snoozed_until

        stmt = (
            update(Reminder)
            .where(Reminder.id == reminder_id)
            .values(**update_values)
            .returning(Reminder)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        updated_reminder = result.scalar_one_or_none()

        if updated_reminder:
            logger.info("Reminder status updated: id=%s, status=%s", reminder_id, status)
        return updated_reminder

    async def delete(self, reminder_id: UUID, user_id: UUID) -> bool:
        """
        Delete a reminder, filtered by user_id.

        Args:
            reminder_id: UUID of the reminder to delete
            user_id: UUID of the owning user

        Returns:
            bool: True if reminder was deleted, False if not found
        """
        stmt = delete(Reminder).where(
            Reminder.id == reminder_id,
            Reminder.user_id == user_id,
        )
        result = await self.session.execute(stmt)
        await self.session.flush()

        deleted_count = result.rowcount
        if deleted_count > 0:
            logger.info("Reminder deleted: id=%s, user_id=%s", reminder_id, user_id)
            return True
        else:
            logger.debug("Reminder not found for deletion: id=%s, user_id=%s", reminder_id, user_id)
            return False

    async def delete_by_task(self, task_id: UUID, user_id: UUID) -> int:
        """
        Delete all reminders for a task.

        Args:
            task_id: UUID of the task
            user_id: UUID of the owning user

        Returns:
            int: Number of reminders deleted
        """
        stmt = delete(Reminder).where(
            Reminder.task_id == task_id,
            Reminder.user_id == user_id,
        )
        result = await self.session.execute(stmt)
        await self.session.flush()

        deleted_count = result.rowcount
        logger.info("Deleted %d reminders for task_id=%s", deleted_count, task_id)
        return deleted_count
