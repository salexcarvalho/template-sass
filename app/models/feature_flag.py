from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import TenantBaseModel

if TYPE_CHECKING:
    from app.models.organization import Organization


class FeatureFlag(TenantBaseModel):
    __tablename__ = "feature_flags"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    organization: Mapped[Organization] = relationship(
        "Organization",
        back_populates="feature_flags",
        primaryjoin="Organization.id == foreign(FeatureFlag.tenant_id)",
        viewonly=False,
        lazy="noload",
    )
