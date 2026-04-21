from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserStatus
from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import Page, PageParams
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate, UserWithRolesResponse


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)

    async def create(self, data: UserCreate) -> User:
        existing = await self.repo.get_by_email(data.email, data.organization_id)
        if existing:
            raise ConflictError(f"User with email '{data.email}' already exists in this organization")

        user = await self.repo.create(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            phone=data.phone,
            organization_id=data.organization_id,
            tenant_id=data.organization_id,
            status=UserStatus.PENDING,
        )
        return user

    async def get_by_id(self, user_id: UUID, tenant_id: UUID) -> User:
        user = await self.repo.get(user_id)
        if user is None or user.tenant_id != tenant_id:
            raise NotFoundError("User not found")
        return user

    async def update(self, user_id: UUID, tenant_id: UUID, data: UserUpdate) -> User:
        user = await self.get_by_id(user_id, tenant_id)
        updates = data.model_dump(exclude_unset=True)
        return await self.repo.update(user, **updates)

    async def delete(self, user_id: UUID, tenant_id: UUID) -> None:
        user = await self.get_by_id(user_id, tenant_id)
        await self.repo.delete(user)

    async def list_paginated(self, tenant_id: UUID, params: PageParams) -> Page[User]:
        items = await self.repo.list_by_tenant(
            tenant_id, offset=params.offset, limit=params.limit
        )
        total = await self.repo.count(filters={"tenant_id": tenant_id})
        return Page.create(items, total, params)

    async def activate(self, user_id: UUID, tenant_id: UUID) -> User:
        user = await self.get_by_id(user_id, tenant_id)
        return await self.repo.update(user, status=UserStatus.ACTIVE, email_verified=True)
