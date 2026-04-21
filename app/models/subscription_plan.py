from __future__ import annotations

from sqlalchemy import Boolean, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import BillingInterval
from app.models.base import BaseModel


class SubscriptionPlan(BaseModel):
    __tablename__ = "subscription_plans"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    slug: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    interval: Mapped[BillingInterval] = mapped_column(
        String(20), nullable=False, default=BillingInterval.MONTHLY
    )
    trial_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    stripe_price_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    stripe_product_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Feature limits (JSON or individual columns — using individual for clarity)
    max_users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_storage_mb: Mapped[int | None] = mapped_column(Integer, nullable=True)
    features_json: Mapped[str | None] = mapped_column(Text, nullable=True)
