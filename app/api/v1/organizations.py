from uuid import UUID

from fastapi import APIRouter, Depends

from app.core.dependencies import CurrentTenantID, DBSession, require_role
from app.schemas.organization import OrganizationCreate, OrganizationResponse, OrganizationUpdate
from app.services.organization import OrganizationService

router = APIRouter()


@router.post("", response_model=OrganizationResponse, status_code=201)
async def create_organization(body: OrganizationCreate, db: DBSession) -> OrganizationResponse:
    service = OrganizationService(db)
    org = await service.create(body)
    return OrganizationResponse.model_validate(org)


@router.get("/me", response_model=OrganizationResponse)
async def get_my_organization(tenant_id: CurrentTenantID, db: DBSession) -> OrganizationResponse:
    service = OrganizationService(db)
    org = await service.get_by_id(tenant_id)
    return OrganizationResponse.model_validate(org)


@router.patch(
    "/me",
    response_model=OrganizationResponse,
    dependencies=[Depends(require_role("admin", "superadmin"))],
)
async def update_my_organization(
    body: OrganizationUpdate,
    tenant_id: CurrentTenantID,
    db: DBSession,
) -> OrganizationResponse:
    service = OrganizationService(db)
    org = await service.update(tenant_id, body)
    return OrganizationResponse.model_validate(org)
