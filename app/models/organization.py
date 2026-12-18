from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.feature_flag import FeatureFlag
    from app.models.subscription import Subscription
    from app.models.user import User


class Organization(BaseModel):
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    domain: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    logo_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_: Mapped[str | None] = mapped_column("metadata", Text, nullable=True)

    # Relationships
    users: Mapped[list[User]] = relationship("User", back_populates="organization", lazy="selectin")
    subscriptions: Mapped[list[Subscription]] = relationship(
        "Subscription", back_populates="organization", lazy="noload"
    )
    feature_flags: Mapped[list[FeatureFlag]] = relationship(
        "FeatureFlag",
        back_populates="organization",
        primaryjoin="Organization.id == foreign(FeatureFlag.tenant_id)",
        lazy="noload",
    )
