from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import (
    CurrentTenantID,
    DBSession,
    get_current_tenant_id,
    require_permission,
)
from app.core.pagination import Page
from app.schemas.notification import (
    NotificationCreate,
    NotificationLogResponse,
    NotificationResponse,
)
from app.services.notification import NotificationService

router = APIRouter()


@router.post(
    "",
    response_model=NotificationResponse,
    status_code=201,
    dependencies=[Depends(require_permission("notifications:write"))],
)
async def queue_notification(
    body: NotificationCreate,
    tenant_id: CurrentTenantID,
    db: DBSession,
) -> NotificationResponse:
    service = NotificationService(db)
    notification = await service.queue(tenant_id, body)
    return NotificationResponse.model_validate(notification)


@router.get(
    "",
    response_model=Page[NotificationResponse],
    dependencies=[Depends(require_permission("notifications:read"))],
)
async def list_notifications(
    tenant_id: CurrentTenantID,
    db: DBSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> Page[NotificationResponse]:
    service = NotificationService(db)
    items = await service.repo.list_by_tenant(
        tenant_id,
        offset=(page - 1) * page_size,
        limit=page_size,
    )
    total = await service.repo.count(filters={"tenant_id": tenant_id})
    return Page[NotificationResponse](
        items=[NotificationResponse.model_validate(n) for n in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=max(1, -(-total // page_size)),
    )


@router.get(
    "/{notification_id}/logs",
    response_model=list[NotificationLogResponse],
    dependencies=[
        Depends(require_permission("notifications:read")),
        Depends(get_current_tenant_id),
    ],
)
async def get_notification_logs(
    notification_id: UUID,
    db: DBSession,
) -> list[NotificationLogResponse]:
    service = NotificationService(db)
    await service.repo.get_or_raise(notification_id)
    logs = await service.log_repo.list_by_notification(notification_id)
    return [NotificationLogResponse.model_validate(log) for log in logs]
