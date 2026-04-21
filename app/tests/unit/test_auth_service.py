from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password
from app.models.organization import Organization
from app.models.user import User
from app.services.auth import AuthService


@pytest.mark.asyncio
async def test_login_success(db: AsyncSession, admin_user: User) -> None:
    service = AuthService(db)
    tokens = await service.login(admin_user.email, "Admin123!")
    assert tokens.access_token
    assert tokens.refresh_token
    assert tokens.token_type == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(db: AsyncSession, admin_user: User) -> None:
    from app.core.exceptions import AuthenticationError

    service = AuthService(db)
    with pytest.raises(AuthenticationError):
        await service.login(admin_user.email, "WrongPassword!")


@pytest.mark.asyncio
async def test_login_nonexistent_user(db: AsyncSession) -> None:
    from app.core.exceptions import AuthenticationError

    service = AuthService(db)
    with pytest.raises(AuthenticationError):
        await service.login("nobody@example.com", "SomePassword!")


@pytest.mark.asyncio
async def test_token_contains_tenant(db: AsyncSession, admin_user: User) -> None:
    from app.core.security import decode_access_token

    service = AuthService(db)
    tokens = await service.login(admin_user.email, "Admin123!")
    payload = decode_access_token(tokens.access_token)
    assert payload["tenant_id"] == str(admin_user.tenant_id)
