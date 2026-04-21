from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, ConflictError, NotFoundError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import TokenResponse


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.user_repo = UserRepository(session)

    async def login(self, email: str, password: str) -> TokenResponse:
        user = await self.user_repo.get_by_email_any_tenant(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")

        if user.status != "active":
            raise AuthenticationError(f"Account is {user.status}")

        return self._build_token_response(user)

    async def refresh(self, refresh_token: str) -> TokenResponse:
        try:
            payload = decode_refresh_token(refresh_token)
        except ValueError as exc:
            raise AuthenticationError(str(exc)) from exc

        user_id = UUID(payload["sub"])
        user = await self.user_repo.get(user_id)
        if user is None:
            raise AuthenticationError("User not found")

        return self._build_token_response(user)

    def _build_token_response(self, user: User) -> TokenResponse:
        permissions = [
            p.name
            for role in user.roles
            for p in role.permissions
        ]
        roles = [r.name for r in user.roles]

        extra_claims = {
            "tenant_id": str(user.tenant_id),
            "organization_id": str(user.organization_id),
            "roles": roles,
            "permissions": permissions,
            "is_superadmin": user.is_superadmin,
        }

        access_token = create_access_token(str(user.id), extra_claims)
        refresh_token = create_refresh_token(str(user.id))

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )
