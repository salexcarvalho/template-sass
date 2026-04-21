from __future__ import annotations

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import AIProvider
from app.models.base import TenantBaseModel


class AIProviderConfig(TenantBaseModel):
    __tablename__ = "ai_provider_configs"

    provider: Mapped[AIProvider] = mapped_column(String(30), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    api_key_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)
    base_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    extra_config_json: Mapped[str | None] = mapped_column(Text, nullable=True)
