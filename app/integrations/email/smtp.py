from __future__ import annotations

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)


class SMTPEmailProvider:
    async def send(
        self,
        to: str,
        subject: str,
        body: str,
        html: str | None = None,
    ) -> str | None:
        msg = MIMEMultipart("alternative")
        msg["From"] = settings.SMTP_FROM
        msg["To"] = to
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))
        if html:
            msg.attach(MIMEText(html, "html"))

        try:
            await aiosmtplib.send(
                msg,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USER or None,
                password=settings.SMTP_PASSWORD or None,
                use_tls=settings.SMTP_SSL,
                start_tls=settings.SMTP_TLS,
            )
            logger.info("email.sent", to=to, subject=subject)
            return None
        except Exception as exc:
            logger.error("email.failed", to=to, error=str(exc))
            raise ExternalServiceError(f"Failed to send email: {exc}") from exc
