"""
Reminder Service for business logic.

Handles reminder calculation, validation, and management.
"""

import logging
import re
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..models.reminder import Reminder, ReminderCreate, ReminderStatus
from ..repositories.reminder_repository import ReminderRepository

logger = logging.getLogger(__name__)


class ReminderService:
    """
    Service for reminder business logic.

    Handles reminder time calculation from relative offsets.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize the ReminderService.

        Args:
            session: Async database session
        """
        self.session = session
        self.repository = ReminderRepository(session)

    def parse_reminder_offset(self, offset: str) -> Optional[timedelta]:
        """
        Parse a reminder offset string into a timedelta.

        Supports formats like:
        - "-1 day", "-2 days"
        - "-1 hour", "-2 hours"
        - "-30 minutes", "-30 mins"
        - "-1 week", "-2 weeks"

        Args:
            offset: Offset string (e.g., "-1 day")

        Returns:
            Optional[timedelta]: Parsed timedelta, or None if invalid
        """
        # Pattern: optional minus, number, space, unit
        pattern = r'^(-?)(\d+)\s+(day|days|hour|hours|minute|minutes|mins|min|week|weeks)s?$'
        match = re.match(pattern, offset.strip().lower())

        if not match:
            logger.warning("Invalid reminder offset format: %s", offset)
            return None

        sign = match.group(1)
        value = int(match.group(2))
        unit = match.group(3)

        # Convert to timedelta
        if unit in ['day', 'days']:
            delta = timedelta(days=value)
        elif unit in ['hour', 'hours']:
            delta = timedelta(hours=value)
        elif unit in ['minute', 'minutes', 'mins', 'min']:
            delta = timedelta(minutes=value)
        elif unit in ['week', 'weeks']:
            delta = timedelta(weeks=value)
        else:
            logger.warning("Unknown time unit: %s", unit)
            return None

        # Apply sign (negative means before due date)
        if sign == '-':
            delta = -delta

        return delta

    def calculate_reminder_time(
        self,
        due_date: datetime,
        offset: str
    ) -> Optional[datetime]:
        """
        Calculate absolute reminder time from due date and offset.

        Args:
            due_date: Task due date
            offset: Reminder offset string (e.g., "-1 day")

        Returns:
            Optional[datetime]: Calculated reminder time, or None if invalid
        """
        delta = self.parse_reminder_offset(offset)
        if delta is None:
            return None

        reminder_time = due_date + delta

        # Ensure reminder time is in the future
        now = datetime.utcnow()
        if reminder_time <= now:
            logger.warning(
                "Calculated reminder time %s is in the past (now: %s)",
                reminder_time,
                now
            )
            # Still return it, but log the warning
            # The caller can decide whether to accept it

        return reminder_time

    async def create_reminder(
        self,
        task_id: UUID,
        user_id: UUID,
        due_date: datetime,
        reminder_data: ReminderCreate
    ) -> Tuple[Optional[Reminder], Optional[str]]:
        """
        Create a new reminder for a task.

        Args:
            task_id: UUID of the task
            user_id: UUID of the owning user
            due_date: Task due date
            reminder_data: Reminder creation data

        Returns:
            Tuple[Optional[Reminder], Optional[str]]: (Created reminder, error message)
        """
        # Calculate reminder time from offset
        reminder_time = self.calculate_reminder_time(due_date, reminder_data.reminder_offset)
        if reminder_time is None:
            return None, f"Invalid reminder offset: {reminder_data.reminder_offset}"

        # Validate channels
        valid_channels = {'in_app', 'email', 'push'}
        invalid_channels = set(reminder_data.channels) - valid_channels
        if invalid_channels:
            return None, f"Invalid notification channels: {invalid_channels}"

        # Create reminder
        try:
            reminder = await self.repository.create(
                task_id=task_id,
                user_id=user_id,
                reminder_data=reminder_data,
                reminder_time=reminder_time
            )
            return reminder, None
        except Exception as e:
            logger.error("Failed to create reminder: %s", e)
            return None, "Failed to create reminder"

    async def get_reminders_for_task(
        self,
        task_id: UUID,
        user_id: UUID
    ) -> List[Reminder]:
        """
        Get all reminders for a task.

        Args:
            task_id: UUID of the task
            user_id: UUID of the owning user

        Returns:
            List[Reminder]: List of reminders
        """
        return await self.repository.get_by_task(task_id, user_id)

    async def delete_reminder(
        self,
        reminder_id: UUID,
        user_id: UUID
    ) -> bool:
        """
        Delete a reminder.

        Args:
            reminder_id: UUID of the reminder
            user_id: UUID of the owning user

        Returns:
            bool: True if deleted, False if not found
        """
        return await self.repository.delete(reminder_id, user_id)

    async def snooze_reminder(
        self,
        reminder_id: UUID,
        user_id: UUID,
        snooze_duration: timedelta
    ) -> Optional[Reminder]:
        """
        Snooze a reminder for a specified duration.

        Args:
            reminder_id: UUID of the reminder
            user_id: UUID of the owning user
            snooze_duration: How long to snooze

        Returns:
            Optional[Reminder]: Updated reminder if found, None otherwise
        """
        # Get the reminder
        reminder = await self.repository.get_by_id(reminder_id, user_id)
        if not reminder:
            return None

        # Calculate snooze time
        snoozed_until = datetime.utcnow() + snooze_duration

        # Update status
        return await self.repository.update_status(
            reminder_id,
            ReminderStatus.SNOOZED,
            snoozed_until
        )

    async def recalculate_reminders_for_task(
        self,
        task_id: UUID,
        user_id: UUID,
        new_due_date: datetime
    ) -> int:
        """
        Recalculate all reminder times when a task's due date changes.

        Args:
            task_id: UUID of the task
            user_id: UUID of the owning user
            new_due_date: New due date

        Returns:
            int: Number of reminders recalculated
        """
        # Get all reminders for the task
        reminders = await self.repository.get_by_task(task_id, user_id)

        recalculated_count = 0
        for reminder in reminders:
            if reminder.reminder_offset and reminder.status == ReminderStatus.PENDING:
                # Recalculate reminder time
                new_reminder_time = self.calculate_reminder_time(
                    new_due_date,
                    reminder.reminder_offset
                )
                if new_reminder_time:
                    # Update reminder time
                    await self.repository.update_status(
                        reminder.id,
                        ReminderStatus.PENDING,
                        None
                    )
                    recalculated_count += 1

        logger.info(
            "Recalculated %d reminders for task_id=%s",
            recalculated_count,
            task_id
        )
        return recalculated_count

    async def get_pending_reminders(
        self,
        time_window_minutes: int = 5
    ) -> List[Reminder]:
        """
        Get pending reminders due within the next N minutes.

        Used by background job to find reminders to send.

        Args:
            time_window_minutes: Time window in minutes (default: 5)

        Returns:
            List[Reminder]: List of pending reminders
        """
        now = datetime.utcnow()
        end_time = now + timedelta(minutes=time_window_minutes)

        return await self.repository.get_pending_reminders(now, end_time)

    async def mark_reminder_sent(self, reminder_id: UUID) -> Optional[Reminder]:
        """
        Mark a reminder as sent.

        Args:
            reminder_id: UUID of the reminder

        Returns:
            Optional[Reminder]: Updated reminder if found, None otherwise
        """
        return await self.repository.update_status(reminder_id, ReminderStatus.SENT)
