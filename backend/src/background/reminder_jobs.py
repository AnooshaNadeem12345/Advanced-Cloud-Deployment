"""
Background jobs for reminder delivery.

Processes pending reminders and sends notifications.
"""

import logging
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db_session
from ..services.reminder_service import ReminderService
from ..services.notification_service import get_notification_service
from ..repositories.task_repository import TaskRepository

logger = logging.getLogger(__name__)


async def process_pending_reminders():
    """
    Background job to process pending reminders.

    Runs every minute to check for reminders that need to be sent.
    """
    logger.info("Reminder job started - checking pending reminders")

    try:
        # Get database session
        async for session in get_db_session():
            reminder_service = ReminderService(session)
            notification_service = get_notification_service()
            task_repository = TaskRepository(session)

            # Get pending reminders due in the next 5 minutes
            pending_reminders = await reminder_service.get_pending_reminders(
                time_window_minutes=5
            )

            logger.info("Found %d pending reminder(s) due in next 5 minutes", len(pending_reminders))

            for reminder in pending_reminders:
                try:
                    # Get the associated task
                    task = await task_repository.get_by_id(reminder.task_id, reminder.user_id)
                    if not task:
                        logger.warning("Task not found for reminder_id=%s", reminder.id)
                        continue

                    # Format due date for notification
                    due_date_str = task.due_date.strftime("%Y-%m-%d %H:%M UTC") if task.due_date else "No due date"

                    # Send notification through configured channels
                    logger.info(
                        "Sending reminder reminder_id=%s via channels: %s",
                        reminder.id,
                        reminder.channels
                    )

                    results = await notification_service.send_reminder(
                        user_id=reminder.user_id,
                        task_id=task.id,
                        task_title=task.title,
                        due_date=due_date_str,
                        channels=reminder.channels
                    )

                    # Check if at least one channel succeeded
                    if any(results.values()):
                        # Mark reminder as sent
                        await reminder_service.mark_reminder_sent(reminder.id)
                        await session.commit()
                        logger.info("Reminder sent successfully - reminder_id=%s", reminder.id)
                    else:
                        logger.error("All notification channels failed for reminder_id=%s", reminder.id)

                except Exception as e:
                    logger.error("Error processing reminder_id=%s: %s", reminder.id, e)
                    await session.rollback()
                    continue

            logger.info("Reminder job completed")

    except Exception as e:
        logger.error("Reminder job failed: %s", e)


def register_reminder_jobs(scheduler):
    """
    Register reminder-related background jobs with the scheduler.

    Args:
        scheduler: BackgroundScheduler instance
    """
    # Run reminder processing every minute
    scheduler.add_job(
        process_pending_reminders,
        trigger='interval',
        minutes=1,
        id='process_pending_reminders',
        name='Process Pending Reminders',
        replace_existing=True
    )
    logger.info("Registered reminder job: process_pending_reminders (every 1 minute)")
