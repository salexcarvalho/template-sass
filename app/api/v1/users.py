from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import (
    CurrentTenantID,
    CurrentUserID,
    DBSession,
    require_permission,
)
from app.core.pagination import Page, PageParams
from app.schemas.user import UserCreate, UserResponse, UserUpdate, UserWithRolesResponse
from app.services.user import UserService

router = APIRouter()


@router.get("/me", response_model=UserWithRolesResponse)
async def get_me(
    user_id: CurrentUserID,
    tenant_id: CurrentTenantID,
    db: DBSession,
) -> UserWithRolesResponse:
    service = UserService(db)
    user = await service.get_by_id(user_id, tenant_id)
    return UserWithRolesResponse.model_validate(user)


@router.get(
    "",
    response_model=Page[UserResponse],
    dependencies=[Depends(require_permission("users:read"))],
)
async def list_users(
    tenant_id: CurrentTenantID,
    db: DBSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> Page[UserResponse]:
    service = UserService(db)
    result = await service.list_paginated(tenant_id, PageParams(page=page, page_size=page_size))
    return Page[UserResponse](
        items=[UserResponse.model_validate(u) for u in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
        pages=result.pages,
    )


@router.post(
    "",
    response_model=UserResponse,
    status_code=201,
    dependencies=[Depends(require_permission("users:write"))],
)
async def create_user(body: UserCreate, db: DBSession) -> UserResponse:
    service = UserService(db)
    user = await service.create(body)
    return UserResponse.model_validate(user)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_permission("users:write"))],
)
async def update_user(
    user_id: UUID,
    body: UserUpdate,
    tenant_id: CurrentTenantID,
    db: DBSession,
) -> UserResponse:
    service = UserService(db)
    user = await service.update(user_id, tenant_id, body)
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    status_code=204,
    dependencies=[Depends(require_permission("users:delete"))],
)
async def delete_user(
    user_id: UUID,
    tenant_id: CurrentTenantID,
    db: DBSession,
) -> None:
    service = UserService(db)
    await service.delete(user_id, tenant_id)
