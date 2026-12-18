from fastapi import APIRouter

from app.api.v1 import (
    ai,
    audit,
    auth,
    billing,
    files,
    health,
    notifications,
    organizations,
    users,
    webhooks,
)

api_v1_router = APIRouter()

api_v1_router.include_router(health.router, tags=["Health"])
api_v1_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_v1_router.include_router(users.router, prefix="/users", tags=["Users"])
api_v1_router.include_router(organizations.router, prefix="/organizations", tags=["Organizations"])
api_v1_router.include_router(billing.router, prefix="/billing", tags=["Billing"])
api_v1_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_v1_router.include_router(ai.router, prefix="/ai", tags=["AI"])
api_v1_router.include_router(files.router, prefix="/files", tags=["Files"])
api_v1_router.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])
api_v1_router.include_router(audit.router, prefix="/audit", tags=["Audit"])
