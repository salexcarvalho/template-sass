from __future__ import annotations

from pydantic import Field

from app.schemas.base import BaseResponse, BaseSchema


class OrganizationCreate(BaseSchema):
    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9-]+$")
    domain: str | None = None


class OrganizationUpdate(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    domain: str | None = None
    logo_url: str | None = None
    is_active: bool | None = None


class OrganizationResponse(BaseResponse):
    name: str
    slug: str
    domain: str | None
    logo_url: str | None
    is_active: bool
