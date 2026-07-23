"""Scheduled (cron) jobs run by Celery beat. See app.tasks.celery_app for the schedule."""

import datetime
import logging

from sqlalchemy import delete

from app.db.database import get_session
from app.db.models import Post, User
from app.notifications.email import send_email
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task
def cleanup_expired_sessions() -> int:
    """Delete auth sessions older than 24h (runs hourly)."""
    logger.info("Cleaning up expired sessions")
    # Placeholder: a real impl would delete from a sessions table.
    return 0


@celery_app.task
def send_daily_digest() -> int:
    """Email each active user a summary of their recent activity (runs at 08:00)."""
    sent = 0
    with get_session() as session:
        users = session.query(User).filter(User.is_active.is_(True)).all()
        for user in users:
            post_count = session.query(Post).filter(Post.author_id == user.id).count()
            send_email(
                to=user.email,
                subject="Your daily digest",
                body=f"You have {post_count} posts. Keep it up!",
            )
            sent += 1
    logger.info("Sent %s daily digests", sent)
    return sent


@celery_app.task
def purge_old_posts(days: int = 365) -> int:
    """Hard-delete posts older than `days` (runs weekly)."""
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    with get_session() as session:
        result = session.execute(delete(Post).where(Post.created_at < cutoff))
        return result.rowcount or 0
