from __future__ import annotations

import time
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ExternalServiceError
from app.integrations.base import BaseAIProvider
from app.repositories.ai import AIInteractionLogRepository, AIProviderConfigRepository
from app.schemas.ai import AICompletionRequest, AICompletionResponse


class AIService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.config_repo = AIProviderConfigRepository(session)
        self.log_repo = AIInteractionLogRepository(session)

    async def complete(
        self,
        tenant_id: UUID,
        user_id: UUID,
        request: AICompletionRequest,
    ) -> AICompletionResponse:
        config = await self.config_repo.get_active_by_tenant(tenant_id)

        provider_name = request.provider or (config.provider if config else None) or "openai"
        model = request.model or (config.model if config else None) or "gpt-4o-mini"

        provider = self._get_provider(provider_name)

        start = time.perf_counter()
        try:
            result = await provider.complete(
                prompt=request.prompt,
                model=model,
                max_tokens=request.max_tokens,
                temperature=request.temperature,
            )
        except Exception as exc:
            latency_ms = int((time.perf_counter() - start) * 1000)
            log = await self.log_repo.create(
                tenant_id=tenant_id,
                user_id=user_id,
                provider=provider_name,
                model=model,
                prompt=request.prompt,
                error=str(exc),
                latency_ms=latency_ms,
                context_ref=request.context_ref,
            )
            raise ExternalServiceError(f"AI provider error: {exc}") from exc

        latency_ms = int((time.perf_counter() - start) * 1000)
        log = await self.log_repo.create(
            tenant_id=tenant_id,
            user_id=user_id,
            provider=provider_name,
            model=model,
            prompt=request.prompt,
            response=result.text,
            tokens_input=result.tokens_input,
            tokens_output=result.tokens_output,
            latency_ms=latency_ms,
            context_ref=request.context_ref,
        )

        return AICompletionResponse(
            response=result.text,
            provider=provider_name,
            model=model,
            tokens_input=result.tokens_input,
            tokens_output=result.tokens_output,
            latency_ms=latency_ms,
            log_id=log.id,
        )

    def _get_provider(self, provider_name: str) -> BaseAIProvider:
        from app.integrations.ollama.client import OllamaProvider
        from app.integrations.openai.client import OpenAIProvider

        if provider_name == "openai":
            return OpenAIProvider()
        if provider_name == "ollama":
            return OllamaProvider()
        raise ExternalServiceError(f"Unknown AI provider: {provider_name}")
