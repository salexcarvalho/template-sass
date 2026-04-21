from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated
from uuid import UUID

import structlog
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import AuthenticationError, AuthorizationError
from app.core.security import decode_access_token
from app.infrastructure.database import AsyncSessionLocal

bearer_scheme = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Provide an async database session per request."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


DBSession = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    """Decode and validate JWT, returning its payload."""
    if credentials is None:
        raise AuthenticationError("Missing authorization token")
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise AuthenticationError(str(exc)) from exc
    return payload


TokenPayload = Annotated[dict, Depends(get_current_user_payload)]


async def get_current_user_id(payload: TokenPayload) -> UUID:
    """Extract current user UUID from token payload."""
    try:
        return UUID(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise AuthenticationError("Invalid token subject") from exc


CurrentUserID = Annotated[UUID, Depends(get_current_user_id)]


async def get_current_tenant_id(payload: TokenPayload) -> UUID:
    """Extract tenant (organization) UUID from token payload."""
    try:
        return UUID(payload["tenant_id"])
    except (KeyError, ValueError) as exc:
        raise AuthenticationError("Token missing tenant context") from exc


CurrentTenantID = Annotated[UUID, Depends(get_current_tenant_id)]


def require_permission(permission: str):
    """
    Dependency factory that verifies the current user has a specific permission.

    Usage:
        @router.get("/resource", dependencies=[Depends(require_permission("resource:read"))])
    """

    async def _check(payload: TokenPayload) -> None:
        permissions: list[str] = payload.get("permissions", [])
        roles: list[str] = payload.get("roles", [])

        # Superadmin has all permissions
        if "superadmin" in roles:
            return

        if permission not in permissions:
            raise AuthorizationError(
                f"Permission '{permission}' is required"
            )

    return Depends(_check)


def require_role(*roles: str):
    """
    Dependency factory that verifies the current user has one of the given roles.

    Usage:
        @router.delete("/resource", dependencies=[Depends(require_role("admin", "superadmin"))])
    """

    async def _check(payload: TokenPayload) -> None:
        user_roles: list[str] = payload.get("roles", [])
        if not any(r in user_roles for r in roles):
            raise AuthorizationError(
                f"One of roles {list(roles)} is required"
            )

    return Depends(_check)
