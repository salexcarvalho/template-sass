from __future__ import annotations

import hashlib
import hmac
from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)


class StripeClient:
    BASE_URL = "https://api.stripe.com/v1"

    def __init__(self, secret_key: str | None = None) -> None:
        self.secret_key = secret_key or settings.STRIPE_SECRET_KEY

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.secret_key}"}

    async def create_checkout_session(
        self,
        price_id: str,
        customer_email: str,
        success_url: str,
        cancel_url: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "mode": "subscription",
            "line_items[0][price]": price_id,
            "line_items[0][quantity]": "1",
            "customer_email": customer_email,
            "success_url": success_url,
            "cancel_url": cancel_url,
        }
        if metadata:
            for k, v in metadata.items():
                payload[f"metadata[{k}]"] = str(v)

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/checkout/sessions",
                data=payload,
                headers=self._headers(),
            )

        if response.status_code != 200:
            raise ExternalServiceError(f"Stripe error: {response.text}")

        result: dict[str, Any] = response.json()
        return result

    def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """Verify Stripe webhook signature (HMAC-SHA256)."""
        secret = settings.STRIPE_WEBHOOK_SECRET
        if not secret:
            return False

        parts = dict(part.split("=", 1) for part in signature.split(",") if "=" in part)
        timestamp = parts.get("t", "")
        sig_hash = parts.get("v1", "")

        signed_payload = f"{timestamp}.{payload.decode()}"
        expected = hmac.new(secret.encode(), signed_payload.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, sig_hash)
