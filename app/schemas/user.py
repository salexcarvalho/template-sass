from __future__ import annotations

from uuid import UUID

from pydantic import EmailStr, Field

from app.core.enums import UserStatus
from app.schemas.base import BaseResponse, BaseSchema


class UserCreate(BaseSchema):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)
    phone: str | None = None
    organization_id: UUID


class UserUpdate(BaseSchema):
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    phone: str | None = None
    avatar_url: str | None = None
    status: UserStatus | None = None


class UserResponse(BaseResponse):
    email: str
    full_name: str
    phone: str | None
    avatar_url: str | None
    status: UserStatus
    is_superadmin: bool
    email_verified: bool
    organization_id: UUID


class UserWithRolesResponse(UserResponse):
    roles: list["RoleSimple"]


class RoleSimple(BaseSchema):
    id: UUID
    name: str
