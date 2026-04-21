from fastapi import APIRouter

from app.core.dependencies import DBSession
from app.schemas.auth import AccessTokenResponse, LoginRequest, RefreshTokenRequest, TokenResponse
from app.services.auth import AuthService

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: DBSession) -> TokenResponse:
    service = AuthService(db)
    return await service.login(body.email, body.password)


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh_token(body: RefreshTokenRequest, db: DBSession) -> AccessTokenResponse:
    from app.core.security import create_access_token, decode_refresh_token
    from app.core.exceptions import AuthenticationError
    from app.repositories.user import UserRepository
    from uuid import UUID

    try:
        payload = decode_refresh_token(body.refresh_token)
    except ValueError as exc:
        raise AuthenticationError(str(exc)) from exc

    user_id = UUID(payload["sub"])
    repo = UserRepository(db)
    user = await repo.get(user_id)
    if user is None:
        raise AuthenticationError("User not found")

    service = AuthService(db)
    tokens = service._build_token_response(user)
    return AccessTokenResponse(access_token=tokens.access_token)
