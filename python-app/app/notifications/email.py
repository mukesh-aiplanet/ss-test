"""Email delivery over SMTP."""

import smtplib
from email.message import EmailMessage

from app.config import settings


def build_message(to: str, subject: str, body: str, html: str | None = None) -> EmailMessage:
    message = EmailMessage()
    message["From"] = settings.email_from
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    if html:
        message.add_alternative(html, subtype="html")
    return message


def send_email(to: str, subject: str, body: str, html: str | None = None) -> None:
    """Send an email via the configured SMTP server (STARTTLS)."""
    message = build_message(to, subject, body, html)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        if settings.smtp_user:
            server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(message)
