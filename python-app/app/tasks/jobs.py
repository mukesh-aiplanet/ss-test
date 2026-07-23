"""Background tasks executed off the request path via Celery."""

import logging

from app.notifications.email import send_email
from app.notifications.sms import send_sms
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, retry_backoff=True)
def send_welcome_email(self, to_email: str, name: str) -> None:
    """Send a welcome email to a newly registered user."""
    try:
        send_email(
            to=to_email,
            subject="Welcome to SS App 🎉",
            body=f"Hi {name},\n\nThanks for signing up. We're glad to have you!",
        )
    except Exception as exc:  # transient SMTP failures are retried
        logger.exception("Failed to send welcome email to %s", to_email)
        raise self.retry(exc=exc)


@celery_app.task
def send_otp_sms(phone_number: str, code: str) -> None:
    """Send a one-time passcode over SMS."""
    send_sms(phone_number, f"Your SS App verification code is {code}. It expires in 5 minutes.")


@celery_app.task(bind=True, max_retries=5, retry_backoff=True, acks_late=True)
def process_uploaded_image(self, image_path: str) -> dict:
    """Resize/optimize an uploaded image (placeholder for CPU-bound work)."""
    logger.info("Processing image at %s", image_path)
    try:
        # ... imaging work would go here ...
        return {"path": image_path, "status": "processed"}
    except Exception as exc:
        raise self.retry(exc=exc)
