from __future__ import annotations

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)


class WhatsAppClient:
    """
    Generic WhatsApp client backed by the Evolution API.
    Swap the implementation body to support Twilio or Meta Cloud API.
    """

    def __init__(
        self,
        api_url: str | None = None,
        api_key: str | None = None,
    ) -> None:
        self.api_url = api_url or settings.WHATSAPP_API_URL
        self.api_key = api_key or settings.WHATSAPP_API_KEY

    async def send_message(self, to: str, message: str) -> str | None:
        if not self.api_url:
            raise ExternalServiceError("WhatsApp API URL not configured")

        payload = {
            "number": to,
            "textMessage": {"text": message},
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{self.api_url}/message/sendText/default",
                json=payload,
                headers={"apikey": self.api_key},
            )

        if response.status_code not in (200, 201):
            raise ExternalServiceError(f"WhatsApp API error: {response.text}")

        data = response.json()
        message_id: str | None = data.get("key", {}).get("id")
        logger.info("whatsapp.sent", to=to, message_id=message_id)
        return message_id
