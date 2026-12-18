from __future__ import annotations

import asyncio
from collections.abc import Coroutine
from typing import Any, cast

from sqlalchemy.engine import CursorResult

from app.core.logging import get_logger
from app.workers.celery_app import celery

logger = get_logger(__name__)


def _run_async[T](coro: Coroutine[Any, Any, T]) -> T:
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery.task(name="billing_tasks.check_expired_subscriptions")
def check_expired_subscriptions() -> dict[str, Any]:
    """Mark past-due or expired subscriptions. Runs hourly via beat."""
    logger.info("check_expired_subscriptions.start")
    return _run_async(_check_expired())


async def _check_expired() -> dict[str, Any]:
    from datetime import UTC, datetime

    from sqlalchemy import update

    from app.infrastructure.database import AsyncSessionLocal
    from app.models.subscription import Subscription

    now = datetime.now(UTC)
    async with AsyncSessionLocal() as session:
        stmt = (
            update(Subscription)
            .where(
                Subscription.status == "trialing",
                Subscription.trial_ends_at < now,
            )
            .values(status="past_due")
        )
        result = await session.execute(stmt)
        await session.commit()
        count = cast(CursorResult[Any], result).rowcount
        logger.info("check_expired_subscriptions.done", updated=count)
        return {"updated": count}
