from __future__ import annotations

from uuid import UUID

from pydantic import Field

from app.core.enums import NotificationStatus, NotificationType
from app.schemas.base import BaseResponse, BaseSchema


class NotificationCreate(BaseSchema):
    type: NotificationType
    recipient_address: str = Field(min_length=1, max_length=320)
    subject: str | None = Field(default=None, max_length=255)
    body: str
    recipient_user_id: UUID | None = None
    template_id: str | None = None


class NotificationResponse(BaseResponse):
    type: NotificationType
    subject: str | None
    body: str
    recipient_address: str
    status: NotificationStatus
    recipient_user_id: UUID | None
    template_id: str | None


class NotificationLogResponse(BaseResponse):
    notification_id: UUID
    provider: str
    status: str
    provider_message_id: str | None
    error_message: str | None
    attempt: int
