from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.integrations.base import AIResult, BaseAIProvider


class OpenAIProvider(BaseAIProvider):
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.base_url = "https://api.openai.com/v1"

    async def complete(
        self,
        prompt: str,
        model: str,
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> AIResult:
        if not self.api_key:
            raise ExternalServiceError("OpenAI API key not configured")

        payload: dict[str, Any] = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens
        if temperature is not None:
            payload["temperature"] = temperature

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers={"Authorization": f"Bearer {self.api_key}"},
            )

        if response.status_code != 200:
            raise ExternalServiceError(f"OpenAI API error: {response.text}")

        data = response.json()
        choice = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})

        return AIResult(
            text=choice,
            tokens_input=usage.get("prompt_tokens"),
            tokens_output=usage.get("completion_tokens"),
        )
