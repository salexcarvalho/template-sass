from __future__ import annotations

from uuid import UUID

from app.core.enums import AuditAction
from app.schemas.base import BaseResponse, BaseSchema


class AuditLogResponse(BaseResponse):
    user_id: UUID | None
    action: AuditAction
    resource: str
    resource_id: str | None
    description: str | None
    ip_address: str | None


class UploadedFileResponse(BaseResponse):
    original_name: str
    mime_type: str
    size_bytes: int
    url: str
    resource_ref: str | None
    uploaded_by: UUID | None


class HealthResponse(BaseSchema):
    status: str
    database: str
    redis: str
    version: str = "1.0.0"
