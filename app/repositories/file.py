from __future__ import annotations

from uuid import UUID

from sqlalchemy import select

from app.models.uploaded_file import UploadedFile
from app.repositories.base import BaseRepository


class UploadedFileRepository(BaseRepository[UploadedFile]):
    model = UploadedFile

    async def list_by_tenant(
        self, tenant_id: UUID, *, offset: int = 0, limit: int = 20
    ) -> list[UploadedFile]:
        stmt = (
            select(UploadedFile)
            .where(UploadedFile.tenant_id == tenant_id)
            .order_by(UploadedFile.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_resource_ref(self, tenant_id: UUID, ref: str) -> list[UploadedFile]:
        stmt = select(UploadedFile).where(
            UploadedFile.tenant_id == tenant_id,
            UploadedFile.resource_ref == ref,
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
