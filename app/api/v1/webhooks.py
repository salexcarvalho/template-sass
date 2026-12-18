from typing import Any

from fastapi import APIRouter, Request

from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/incoming", include_in_schema=False)
async def receive_webhook(request: Request) -> dict[str, Any]:
    """
    Generic webhook receiver.
    Extend this to handle events from external providers
    (e.g., payment gateways, CRMs, form tools).
    """
    payload = await request.json()
    source = request.headers.get("X-Webhook-Source", "unknown")
    logger.info("webhook.received", source=source, event=payload.get("event"))

    # Dispatch to handler based on source / event type
    # handlers = {
    #     "stripe": handle_stripe,
    #     "whatsapp": handle_whatsapp,
    # }
    # handler = handlers.get(source)
    # if handler:
    #     await handler(payload)

    return {"received": True}
