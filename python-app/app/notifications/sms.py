"""SMS delivery via Twilio."""

import logging

from twilio.rest import Client

from app.config import settings

logger = logging.getLogger(__name__)


def _client() -> Client:
    return Client(settings.twilio_account_sid, settings.twilio_auth_token)


def send_sms(to_number: str, body: str) -> str:
    """Send an SMS and return the provider message SID."""
    message = _client().messages.create(
        to=to_number,
        from_=settings.twilio_from_number,
        body=body,
    )
    logger.info("Sent SMS %s to %s", message.sid, to_number)
    return message.sid
