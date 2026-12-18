from __future__ import annotations

import asyncio
from collections.abc import Coroutine
from typing import Any
from uuid import UUID

from app.core.logging import get_logger
from app.workers.celery_app import celery

logger = get_logger(__name__)


def _run_async[T](coro: Coroutine[Any, Any, T]) -> T:
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery.task(name="ai_tasks.run_completion", max_retries=2)
def run_ai_completion_task(
    tenant_id: str, user_id: str, prompt: str, context_ref: str | None = None
) -> dict[str, Any]:
    """Run an AI completion asynchronously and store the result in the log."""
    logger.info("run_ai_completion_task.start", tenant_id=tenant_id)
    return _run_async(_run_completion(tenant_id, user_id, prompt, context_ref))


async def _run_completion(
    tenant_id: str, user_id: str, prompt: str, context_ref: str | None
) -> dict[str, Any]:
    from app.infrastructure.database import AsyncSessionLocal
    from app.schemas.ai import AICompletionRequest
    from app.services.ai import AIService

    async with AsyncSessionLocal() as session:
        service = AIService(session)
        request = AICompletionRequest(prompt=prompt, context_ref=context_ref)
        result = await service.complete(UUID(tenant_id), UUID(user_id), request)
        await session.commit()
        return {"log_id": str(result.log_id), "tokens_output": result.tokens_output}
