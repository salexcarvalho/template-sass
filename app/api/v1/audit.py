from fastapi import APIRouter, Depends, Query
from uuid import UUID

from app.core.dependencies import CurrentTenantID, DBSession, require_permission
from app.core.pagination import Page
from app.schemas.health import AuditLogResponse
from app.repositories.audit_log import AuditLogRepository

router = APIRouter()


@router.get(
    "",
    response_model=list[AuditLogResponse],
    dependencies=[Depends(require_permission("audit:read"))],
)
async def list_audit_logs(
    tenant_id: CurrentTenantID,
    db: DBSession,
    resource: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
) -> list[AuditLogResponse]:
    repo = AuditLogRepository(db)
    logs = await repo.list_by_tenant(
        tenant_id,
        offset=(page - 1) * page_size,
        limit=page_size,
        resource=resource,
    )
    return [AuditLogResponse.model_validate(log) for log in logs]
