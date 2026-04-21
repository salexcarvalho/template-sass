from fastapi import APIRouter, Depends, Query
from uuid import UUID

from app.core.dependencies import CurrentTenantID, CurrentUserID, DBSession, require_permission
from app.core.pagination import Page, PageParams
from app.schemas.ai import (
    AICompletionRequest,
    AICompletionResponse,
    AIInteractionLogResponse,
    AIProviderConfigCreate,
    AIProviderConfigResponse,
)
from app.services.ai import AIService

router = APIRouter()


@router.post("/complete", response_model=AICompletionResponse)
async def complete(
    body: AICompletionRequest,
    tenant_id: CurrentTenantID,
    user_id: CurrentUserID,
    db: DBSession,
) -> AICompletionResponse:
    service = AIService(db)
    return await service.complete(tenant_id, user_id, body)


@router.get(
    "/logs",
    response_model=list[AIInteractionLogResponse],
    dependencies=[Depends(require_permission("ai:read"))],
)
async def list_ai_logs(
    tenant_id: CurrentTenantID,
    db: DBSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> list[AIInteractionLogResponse]:
    from app.repositories.ai import AIInteractionLogRepository
    repo = AIInteractionLogRepository(db)
    logs = await repo.list_by_tenant(tenant_id, offset=(page - 1) * page_size, limit=page_size)
    return [AIInteractionLogResponse.model_validate(log) for log in logs]


@router.post(
    "/providers",
    response_model=AIProviderConfigResponse,
    status_code=201,
    dependencies=[Depends(require_permission("ai:write"))],
)
async def configure_provider(
    body: AIProviderConfigCreate,
    tenant_id: CurrentTenantID,
    db: DBSession,
) -> AIProviderConfigResponse:
    from app.repositories.ai import AIProviderConfigRepository
    repo = AIProviderConfigRepository(db)
    config = await repo.create(
        tenant_id=tenant_id,
        provider=body.provider,
        model=body.model,
        base_url=body.base_url,
        api_key_encrypted=body.api_key,  # TODO: encrypt before storing
    )
    return AIProviderConfigResponse.model_validate(config)
