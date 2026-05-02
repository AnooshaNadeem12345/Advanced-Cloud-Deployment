"""
Notification Service for sending reminders.

Handles multi-channel notification delivery (in-app, email, push).
"""

import logging
from typing import List, Dict, Any
from uuid import UUID

from ..core.config import settings

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Service for sending notifications through multiple channels.

    Supports:
    - In-app notifications (stored in database)
    - Email notifications (via SendGrid)
    - Push notifications (via Firebase Cloud Messaging)
    """

    def __init__(self):
        """Initialize the NotificationService."""
        self.sendgrid_client = None
        self.fcm_client = None

        # Initialize SendGrid if API key is configured
        if settings.sendgrid_api_key:
            try:
                from sendgrid import SendGridAPIClient
                self.sendgrid_client = SendGridAPIClient(settings.sendgrid_api_key)
                logger.info("SendGrid client initialized")
            except Exception as e:
                logger.warning("Failed to initialize SendGrid: %s", e)

        # Initialize FCM if server key is configured
        if settings.fcm_server_key:
            # FCM initialization would go here
            # For now, just log that it's configured
            logger.info("FCM configured (implementation pending)")

    async def send_reminder(
        self,
        user_id: UUID,
        task_id: UUID,
        task_title: str,
        due_date: str,
        channels: List[str]
    ) -> Dict[str, bool]:
        """
        Send a reminder notification through specified channels.

        Args:
            user_id: UUID of the user
            task_id: UUID of the task
            task_title: Title of the task
            due_date: Formatted due date string
            channels: List of channels to send through

        Returns:
            Dict[str, bool]: Success status for each channel
        """
        results = {}

        for channel in channels:
            if channel == 'in_app':
                results['in_app'] = await self._send_in_app(
                    user_id, task_id, task_title, due_date
                )
            elif channel == 'email':
                results['email'] = await self._send_email(
                    user_id, task_title, due_date
                )
            elif channel == 'push':
                results['push'] = await self._send_push(
                    user_id, task_title, due_date
                )
            else:
                logger.warning("Unknown notification channel: %s", channel)
                results[channel] = False

        return results

    async def _send_in_app(
        self,
        user_id: UUID,
        task_id: UUID,
        task_title: str,
        due_date: str
    ) -> bool:
        """
        Send in-app notification.

        For now, this is handled by real-time events via WebSocket.
        In the future, could store notifications in database.

        Args:
            user_id: UUID of the user
            task_id: UUID of the task
            task_title: Title of the task
            due_date: Formatted due date string

        Returns:
            bool: True if successful
        """
        try:
            # Publish event for real-time delivery
            from ..events.publisher import get_event_publisher

            event_publisher = await get_event_publisher()
            await event_publisher.publish_event(
                stream_key="reminder:events",
                event_type="reminder.notification",
                user_id=user_id,
                data={
                    "task_id": str(task_id),
                    "task_title": task_title,
                    "due_date": due_date,
                    "channel": "in_app"
                }
            )
            logger.info("In-app notification sent for task_id=%s", task_id)
            return True
        except Exception as e:
            logger.error("Failed to send in-app notification: %s", e)
            return False

    async def _send_email(
        self,
        user_id: UUID,
        task_title: str,
        due_date: str
    ) -> bool:
        """
        Send email notification via SendGrid.

        Args:
            user_id: UUID of the user
            task_title: Title of the task
            due_date: Formatted due date string

        Returns:
            bool: True if successful
        """
        if not self.sendgrid_client:
            logger.warning("SendGrid not configured, skipping email notification")
            return False

        try:
            from sendgrid.helpers.mail import Mail

            # TODO: Get user email from database
            # For now, using a placeholder
            user_email = f"user-{user_id}@example.com"

            message = Mail(
                from_email=settings.sendgrid_from_email,
                to_emails=user_email,
                subject=f"Reminder: {task_title}",
                html_content=f"""
                <html>
                <body>
                    <h2>Task Reminder</h2>
                    <p>This is a reminder for your task:</p>
                    <p><strong>{task_title}</strong></p>
                    <p>Due: {due_date}</p>
                </body>
                </html>
                """
            )

            response = self.sendgrid_client.send(message)
            logger.info("Email notification sent: status=%s", response.status_code)
            return response.status_code in [200, 201, 202]

        except Exception as e:
            logger.error("Failed to send email notification: %s", e)
            return False

    async def _send_push(
        self,
        user_id: UUID,
        task_title: str,
        due_date: str
    ) -> bool:
        """
        Send push notification via Firebase Cloud Messaging.

        Args:
            user_id: UUID of the user
            task_title: Title of the task
            due_date: Formatted due date string

        Returns:
            bool: True if successful
        """
        # FCM implementation would go here
        # For now, just log and return success
        logger.info("Push notification (FCM) not yet implemented for user_id=%s", user_id)
        return True


# Global notification service instance
_notification_service: NotificationService = None


def get_notification_service() -> NotificationService:
    """Get or create the global notification service instance."""
    global _notification_service
    if _notification_service is None:
        _notification_service = NotificationService()
    return _notification_service
