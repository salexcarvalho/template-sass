from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.feature_flag import FeatureFlagRepository


class FeatureFlagService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = FeatureFlagRepository(session)

    async def is_enabled(self, tenant_id: UUID, flag_name: str) -> bool:
        return await self.repo.is_enabled(tenant_id, flag_name)

    async def enable(self, tenant_id: UUID, flag_name: str) -> None:
        flag = await self.repo.get_by_name(tenant_id, flag_name)
        if flag:
            await self.repo.update(flag, is_enabled=True)
        else:
            await self.repo.create(tenant_id=tenant_id, name=flag_name, is_enabled=True)

    async def disable(self, tenant_id: UUID, flag_name: str) -> None:
        flag = await self.repo.get_by_name(tenant_id, flag_name)
        if flag:
            await self.repo.update(flag, is_enabled=False)
