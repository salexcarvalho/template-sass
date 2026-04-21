from fastapi import APIRouter, Depends, Request
from uuid import UUID

from app.core.dependencies import CurrentTenantID, DBSession, require_role
from app.schemas.billing import (
    CheckoutResponse,
    CreateCheckoutRequest,
    SubscriptionPlanResponse,
    SubscriptionResponse,
)
from app.services.billing import BillingService

router = APIRouter()


@router.get("/plans", response_model=list[SubscriptionPlanResponse])
async def list_plans(db: DBSession) -> list[SubscriptionPlanResponse]:
    service = BillingService(db)
    plans = await service.list_plans()
    return [SubscriptionPlanResponse.model_validate(p) for p in plans]


@router.get("/subscription", response_model=SubscriptionResponse | None)
async def get_active_subscription(
    tenant_id: CurrentTenantID, db: DBSession
) -> SubscriptionResponse | None:
    service = BillingService(db)
    sub = await service.get_active_subscription(tenant_id)
    return SubscriptionResponse.model_validate(sub) if sub else None


@router.post(
    "/checkout",
    response_model=CheckoutResponse,
    dependencies=[Depends(require_role("admin", "superadmin"))],
)
async def create_checkout(
    body: CreateCheckoutRequest,
    tenant_id: CurrentTenantID,
    db: DBSession,
) -> CheckoutResponse:
    from app.integrations.stripe.client import StripeClient
    from app.repositories.organization import OrganizationRepository
    from sqlalchemy import select
    from app.models.subscription_plan import SubscriptionPlan

    result = await db.execute(
        __import__("sqlalchemy", fromlist=["select"]).select(SubscriptionPlan).where(
            SubscriptionPlan.id == body.plan_id
        )
    )
    plan = result.scalar_one_or_none()
    if not plan or not plan.stripe_price_id:
        from app.core.exceptions import NotFoundError
        raise NotFoundError("Plan not found or not configured for Stripe")

    org_repo = OrganizationRepository(db)
    org = await org_repo.get_or_raise(tenant_id)

    client = StripeClient()
    session_data = await client.create_checkout_session(
        price_id=plan.stripe_price_id,
        customer_email="",  # TODO: pass user email
        success_url=body.success_url,
        cancel_url=body.cancel_url,
        metadata={"organization_id": str(tenant_id)},
    )
    return CheckoutResponse(checkout_url=session_data["url"])


@router.post("/webhook/stripe", include_in_schema=False)
async def stripe_webhook(request: Request, db: DBSession) -> dict:
    from app.core.config import settings
    from app.core.exceptions import AuthenticationError
    from app.integrations.stripe.client import StripeClient

    payload = await request.body()
    signature = request.headers.get("Stripe-Signature", "")

    client = StripeClient()
    if not client.verify_webhook_signature(payload, signature):
        raise AuthenticationError("Invalid Stripe webhook signature")

    import json
    event = json.loads(payload)
    service = BillingService(db)
    await service.handle_stripe_webhook(event["type"], event.get("data", {}).get("object", {}))
    return {"received": True}
