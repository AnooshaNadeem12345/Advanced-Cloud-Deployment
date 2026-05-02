"""
Background job scheduler using APScheduler.

Schedules and executes background jobs for reminders and recurring tasks.
"""

import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.executors.asyncio import AsyncIOExecutor

from ..core.config import settings

logger = logging.getLogger(__name__)


class BackgroundScheduler:
    """
    Manages background job scheduling using APScheduler.

    Jobs:
    - Reminder delivery: Runs every minute
    - Recurring task generation: Runs every hour
    """

    def __init__(self):
        """Initialize the scheduler."""
        jobstores = {
            'default': MemoryJobStore()
        }
        executors = {
            'default': AsyncIOExecutor()
        }
        job_defaults = {
            'coalesce': True,  # Combine missed executions
            'max_instances': 1  # Only one instance of each job at a time
        }

        self.scheduler = AsyncIOScheduler(
            jobstores=jobstores,
            executors=executors,
            job_defaults=job_defaults,
            timezone='UTC'
        )
        self._started = False

    def start(self):
        """Start the scheduler."""
        if not self._started and settings.enable_background_jobs:
            self.scheduler.start()
            self._started = True
            logger.info("Background scheduler started")
        else:
            logger.info("Background jobs disabled in settings")

    def shutdown(self):
        """Shutdown the scheduler gracefully."""
        if self._started:
            self.scheduler.shutdown(wait=True)
            self._started = False
            logger.info("Background scheduler shutdown")

    def add_job(self, func, trigger, **kwargs):
        """
        Add a job to the scheduler.

        Args:
            func: Function to execute
            trigger: Trigger type ('interval', 'cron', etc.)
            **kwargs: Additional job parameters
        """
        if self._started:
            job = self.scheduler.add_job(func, trigger, **kwargs)
            logger.info(f"Added job: {func.__name__} with trigger {trigger}")
            return job
        else:
            logger.warning(f"Cannot add job {func.__name__}: scheduler not started")
            return None


# Global scheduler instance
_scheduler: BackgroundScheduler = None


def get_scheduler() -> BackgroundScheduler:
    """Get or create the global scheduler instance."""
    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler()
    return _scheduler
