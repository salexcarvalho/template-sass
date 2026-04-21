from __future__ import annotations

from uuid import UUID

from sqlalchemy import select

from app.models.notification import Notification
from app.models.notification_log import NotificationLog
from app.repositories.base import BaseRepository


class NotificationRepository(BaseRepository[Notification]):
    model = Notification

    async def list_by_tenant(
        self, tenant_id: UUID, *, offset: int = 0, limit: int = 20
    ) -> list[Notification]:
        stmt = (
            select(Notification)
            .where(Notification.tenant_id == tenant_id)
            .order_by(Notification.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class NotificationLogRepository(BaseRepository[NotificationLog]):
    model = NotificationLog

    async def list_by_notification(self, notification_id: UUID) -> list[NotificationLog]:
        stmt = (
            select(NotificationLog)
            .where(NotificationLog.notification_id == notification_id)
            .order_by(NotificationLog.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
