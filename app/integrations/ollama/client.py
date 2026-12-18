from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.integrations.base import AIResult, BaseAIProvider


class OllamaProvider(BaseAIProvider):
    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = base_url or settings.OLLAMA_BASE_URL

    async def complete(
        self,
        prompt: str,
        model: str,
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> AIResult:
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": False,
        }
        options: dict[str, Any] = {}
        if temperature is not None:
            options["temperature"] = temperature
        if max_tokens is not None:
            options["num_predict"] = max_tokens
        if options:
            payload["options"] = options

        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(f"{self.base_url}/api/generate", json=payload)

        if response.status_code != 200:
            raise ExternalServiceError(f"Ollama API error: {response.text}")

        data = response.json()
        return AIResult(
            text=data.get("response", ""),
            tokens_input=data.get("prompt_eval_count"),
            tokens_output=data.get("eval_count"),
        )
