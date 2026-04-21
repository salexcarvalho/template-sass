from __future__ import annotations

from uuid import UUID

from pydantic import Field

from app.core.enums import AIProvider
from app.schemas.base import BaseResponse, BaseSchema


class AICompletionRequest(BaseSchema):
    prompt: str = Field(min_length=1)
    model: str | None = None
    provider: AIProvider | None = None
    max_tokens: int | None = Field(default=None, ge=1, le=32000)
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    context_ref: str | None = None


class AICompletionResponse(BaseSchema):
    response: str
    provider: AIProvider
    model: str
    tokens_input: int | None
    tokens_output: int | None
    latency_ms: int | None
    log_id: UUID


class AIProviderConfigCreate(BaseSchema):
    provider: AIProvider
    model: str
    api_key: str | None = None
    base_url: str | None = None


class AIProviderConfigResponse(BaseResponse):
    provider: AIProvider
    model: str
    base_url: str | None
    is_active: bool


class AIInteractionLogResponse(BaseResponse):
    provider: AIProvider
    model: str
    prompt: str
    response: str | None
    tokens_input: int | None
    tokens_output: int | None
    latency_ms: int | None
    error: str | None
    context_ref: str | None
