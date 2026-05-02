"""
Background job scheduling infrastructure.

This module provides APScheduler-based background job execution
for reminders and recurring task generation.
"""

from .scheduler import BackgroundScheduler, get_scheduler

__all__ = [
    "BackgroundScheduler",
    "get_scheduler",
]
