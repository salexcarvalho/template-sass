from __future__ import annotations

import asyncio
from collections.abc import Coroutine
from typing import Any
from uuid import UUID

from celery import Task

from app.core.logging import get_logger
from app.workers.celery_app import celery

logger = get_logger(__name__)


def _run_async[T](coro: Coroutine[Any, Any, T]) -> T:
    """Helper to run async code from a sync Celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery.task(name="notification_tasks.send_notification", bind=True, max_retries=3)
def send_notification_task(self: Task[..., dict[str, Any]], notification_id: str) -> dict[str, Any]:
    """Deliver a queued notification via its configured channel."""
    logger.info("send_notification_task.start", notification_id=notification_id)
    return _run_async(_send_notification(self, UUID(notification_id)))


async def _send_notification(
    task: Task[..., dict[str, Any]], notification_id: UUID
) -> dict[str, Any]:

    from app.core.enums import NotificationType
    from app.infrastructure.database import AsyncSessionLocal
    from app.repositories.notification import NotificationRepository

    async with AsyncSessionLocal() as session:
        repo = NotificationRepository(session)
        notification = await repo.get(notification_id)
        if not notification:
            return {"status": "not_found"}

        try:
            if notification.type == NotificationType.EMAIL:
                from app.integrations.email.smtp import SMTPEmailProvider

                provider = SMTPEmailProvider()
                provider_name = "smtp"
                msg_id = await provider.send(
                    to=notification.recipient_address,
                    subject=notification.subject or "(no subject)",
                    body=notification.body,
                )
            elif notification.type == NotificationType.WHATSAPP:
                from app.integrations.whatsapp.client import WhatsAppClient

                client = WhatsAppClient()
                provider_name = "whatsapp"
                msg_id = await client.send_message(
                    to=notification.recipient_address,
                    message=notification.body,
                )
            else:
                return {"status": "unsupported_type"}

            await repo.update(notification, status="sent")
            from app.repositories.notification import NotificationLogRepository

            log_repo = NotificationLogRepository(session)
            await log_repo.create(
                tenant_id=notification.tenant_id,
                notification_id=notification.id,
                provider=provider_name,
                status="sent",
                provider_message_id=msg_id,
            )
            await session.commit()
            return {"status": "sent"}

        except Exception as exc:
            logger.error(
                "send_notification_task.failed",
                error=str(exc),
                notification_id=str(notification_id),
            )
            raise task.retry(exc=exc, countdown=60)
