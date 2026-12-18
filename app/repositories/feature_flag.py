from __future__ import annotations

from uuid import UUID

from sqlalchemy import select

from app.models.feature_flag import FeatureFlag
from app.repositories.base import BaseRepository


class FeatureFlagRepository(BaseRepository[FeatureFlag]):
    model = FeatureFlag

    async def get_by_name(self, tenant_id: UUID, name: str) -> FeatureFlag | None:
        stmt = select(FeatureFlag).where(
            FeatureFlag.tenant_id == tenant_id,
            FeatureFlag.name == name,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def is_enabled(self, tenant_id: UUID, name: str) -> bool:
        flag = await self.get_by_name(tenant_id, name)
        if flag is None:
            from app.core.config import settings

            return settings.FEATURE_FLAG_DEFAULT_STATE
        return flag.is_enabled
