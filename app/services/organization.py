from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.organization import Organization
from app.repositories.organization import OrganizationRepository
from app.schemas.organization import OrganizationCreate, OrganizationUpdate


class OrganizationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = OrganizationRepository(session)

    async def create(self, data: OrganizationCreate) -> Organization:
        existing = await self.repo.get_by_slug(data.slug)
        if existing:
            raise ConflictError(f"Organization with slug '{data.slug}' already exists")

        if data.domain:
            by_domain = await self.repo.get_by_domain(data.domain)
            if by_domain:
                raise ConflictError(f"Domain '{data.domain}' is already taken")

        return await self.repo.create(**data.model_dump())

    async def get_by_id(self, org_id: UUID) -> Organization:
        org = await self.repo.get(org_id)
        if org is None:
            raise NotFoundError("Organization not found")
        return org

    async def update(self, org_id: UUID, data: OrganizationUpdate) -> Organization:
        org = await self.get_by_id(org_id)
        updates = data.model_dump(exclude_unset=True)
        return await self.repo.update(org, **updates)
