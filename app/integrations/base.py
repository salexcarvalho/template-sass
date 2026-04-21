from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AIResult:
    text: str
    tokens_input: int | None = None
    tokens_output: int | None = None


class BaseAIProvider(ABC):
    @abstractmethod
    async def complete(
        self,
        prompt: str,
        model: str,
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> AIResult: ...
