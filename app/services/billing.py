from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.subscription import Subscription
from app.models.subscription_plan import SubscriptionPlan
from app.repositories.base import BaseRepository
from app.repositories.subscription import SubscriptionRepository


class BillingService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.subscription_repo = SubscriptionRepository(session)
        self.plan_repo = BaseRepository.__class_getitem__(SubscriptionPlan)  # type: ignore[misc]

    async def get_active_subscription(self, tenant_id: UUID) -> Subscription | None:
        return await self.subscription_repo.get_active_by_tenant(tenant_id)

    async def list_plans(self) -> list[SubscriptionPlan]:
        from sqlalchemy import select

        stmt = select(SubscriptionPlan).where(SubscriptionPlan.is_active == True)  # noqa: E712
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def subscribe(
        self,
        tenant_id: UUID,
        plan_id: UUID,
        stripe_subscription_id: str | None = None,
        stripe_customer_id: str | None = None,
    ) -> Subscription:
        return await self.subscription_repo.create(
            tenant_id=tenant_id,
            organization_id=tenant_id,
            plan_id=plan_id,
            status="active",
            stripe_subscription_id=stripe_subscription_id,
            stripe_customer_id=stripe_customer_id,
        )

    async def cancel(self, subscription_id: UUID, tenant_id: UUID) -> Subscription:
        from datetime import UTC, datetime

        sub = await self.subscription_repo.get(subscription_id)
        if sub is None or sub.tenant_id != tenant_id:
            raise NotFoundError("Subscription not found")
        return await self.subscription_repo.update(
            sub,
            status="canceled",
            canceled_at=datetime.now(UTC),
        )

    async def handle_stripe_webhook(self, event_type: str, payload: dict) -> None:
        """
        Dispatch Stripe webhook events to the appropriate handler.
        Extend this method to handle additional event types.
        """
        handlers = {
            "customer.subscription.created": self._on_subscription_created,
            "customer.subscription.updated": self._on_subscription_updated,
            "customer.subscription.deleted": self._on_subscription_deleted,
        }
        handler = handlers.get(event_type)
        if handler:
            await handler(payload)

    async def _on_subscription_created(self, payload: dict) -> None:
        pass  # TODO: implement per project needs

    async def _on_subscription_updated(self, payload: dict) -> None:
        stripe_id = payload.get("id")
        if not stripe_id:
            return
        sub = await self.subscription_repo.get_by_stripe_subscription_id(stripe_id)
        if sub:
            await self.subscription_repo.update(sub, status=payload.get("status", sub.status))

    async def _on_subscription_deleted(self, payload: dict) -> None:
        stripe_id = payload.get("id")
        if not stripe_id:
            return
        sub = await self.subscription_repo.get_by_stripe_subscription_id(stripe_id)
        if sub:
            await self.subscription_repo.update(sub, status="canceled")
