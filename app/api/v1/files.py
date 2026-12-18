from uuid import UUID

from fastapi import APIRouter, Depends, UploadFile

from app.core.dependencies import CurrentTenantID, CurrentUserID, DBSession, require_permission
from app.schemas.health import UploadedFileResponse
from app.services.file import FileService

router = APIRouter()


@router.post("", response_model=UploadedFileResponse, status_code=201)
async def upload_file(
    file: UploadFile,
    tenant_id: CurrentTenantID,
    user_id: CurrentUserID,
    db: DBSession,
    resource_ref: str | None = None,
) -> UploadedFileResponse:
    service = FileService(db)
    uploaded = await service.upload(tenant_id, user_id, file, resource_ref)
    return UploadedFileResponse.model_validate(uploaded)


@router.delete(
    "/{file_id}",
    status_code=204,
    dependencies=[Depends(require_permission("files:delete"))],
)
async def delete_file(
    file_id: UUID,
    tenant_id: CurrentTenantID,
    db: DBSession,
) -> None:
    service = FileService(db)
    await service.delete(file_id, tenant_id)
