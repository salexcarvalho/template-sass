from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import NotificationStatus, NotificationType
from app.models.notification import Notification
from app.repositories.notification import NotificationLogRepository, NotificationRepository
from app.schemas.notification import NotificationCreate


class NotificationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = NotificationRepository(session)
        self.log_repo = NotificationLogRepository(session)

    async def create(self, tenant_id: UUID, data: NotificationCreate) -> Notification:
        return await self.repo.create(
            tenant_id=tenant_id,
            **data.model_dump(),
        )

    async def queue(self, tenant_id: UUID, data: NotificationCreate) -> Notification:
        """Create notification record and enqueue it for async delivery."""
        notification = await self.create(tenant_id, data)
        await self.repo.update(notification, status=NotificationStatus.QUEUED)

        # Enqueue to Celery
        from app.workers.tasks.notification_tasks import send_notification_task
        send_notification_task.delay(str(notification.id))

        return notification

    async def mark_sent(
        self,
        notification_id: UUID,
        provider: str,
        provider_message_id: str | None = None,
    ) -> None:
        notification = await self.repo.get_or_raise(notification_id)
        await self.repo.update(notification, status=NotificationStatus.SENT)
        await self.log_repo.create(
            tenant_id=notification.tenant_id,
            notification_id=notification_id,
            provider=provider,
            status="sent",
            provider_message_id=provider_message_id,
            attempt=1,
        )

    async def mark_failed(
        self,
        notification_id: UUID,
        provider: str,
        error: str,
        attempt: int = 1,
    ) -> None:
        notification = await self.repo.get_or_raise(notification_id)
        await self.repo.update(notification, status=NotificationStatus.FAILED)
        await self.log_repo.create(
            tenant_id=notification.tenant_id,
            notification_id=notification_id,
            provider=provider,
            status="failed",
            error_message=error,
            attempt=attempt,
        )
