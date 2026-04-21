from __future__ import annotations

from uuid import UUID

from sqlalchemy import select

from app.models.ai_interaction_log import AIInteractionLog
from app.models.ai_provider_config import AIProviderConfig
from app.repositories.base import BaseRepository


class AIProviderConfigRepository(BaseRepository[AIProviderConfig]):
    model = AIProviderConfig

    async def get_active_by_tenant(self, tenant_id: UUID) -> AIProviderConfig | None:
        stmt = (
            select(AIProviderConfig)
            .where(AIProviderConfig.tenant_id == tenant_id, AIProviderConfig.is_active == True)  # noqa: E712
            .order_by(AIProviderConfig.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


class AIInteractionLogRepository(BaseRepository[AIInteractionLog]):
    model = AIInteractionLog

    async def list_by_tenant(
        self, tenant_id: UUID, *, offset: int = 0, limit: int = 20
    ) -> list[AIInteractionLog]:
        stmt = (
            select(AIInteractionLog)
            .where(AIInteractionLog.tenant_id == tenant_id)
            .order_by(AIInteractionLog.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
