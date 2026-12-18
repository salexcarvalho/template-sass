from __future__ import annotations

import json
from typing import Any
from uuid import UUID

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import AuditAction
from app.repositories.audit_log import AuditLogRepository


class AuditService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = AuditLogRepository(session)

    async def log(
        self,
        tenant_id: UUID,
        action: AuditAction,
        resource: str,
        *,
        user_id: UUID | None = None,
        resource_id: str | None = None,
        description: str | None = None,
        request: Request | None = None,
        changes: dict[str, Any] | None = None,
    ) -> None:
        ip_address: str | None = None
        user_agent: str | None = None

        if request:
            forwarded = request.headers.get("X-Forwarded-For")
            ip_address = (
                forwarded.split(",")[0].strip()
                if forwarded
                else request.client.host
                if request.client
                else None
            )
            user_agent = request.headers.get("User-Agent")

        await self.repo.create(
            tenant_id=tenant_id,
            user_id=user_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            description=description,
            ip_address=ip_address,
            user_agent=user_agent,
            changes_json=json.dumps(changes) if changes else None,
        )
