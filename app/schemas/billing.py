from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from pydantic import Field

from app.core.enums import BillingInterval, SubscriptionStatus
from app.schemas.base import BaseResponse, BaseSchema


class SubscriptionPlanResponse(BaseResponse):
    name: str
    slug: str
    description: str | None
    price: Decimal
    interval: BillingInterval
    trial_days: int
    is_active: bool
    max_users: int | None
    max_storage_mb: int | None


class SubscriptionResponse(BaseResponse):
    organization_id: UUID
    plan_id: UUID
    status: SubscriptionStatus
    stripe_subscription_id: str | None
    trial_ends_at: str | None
    current_period_start: str | None
    current_period_end: str | None
    canceled_at: str | None
    plan: SubscriptionPlanResponse | None = None


class CreateCheckoutRequest(BaseSchema):
    plan_id: UUID
    success_url: str
    cancel_url: str


class CheckoutResponse(BaseSchema):
    checkout_url: str
