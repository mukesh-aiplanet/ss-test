"""Celery application + beat (cron) schedule."""

from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "ss_app",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.jobs", "app.cron.scheduler"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
)

# Periodic (cron) jobs — Celery beat schedule.
celery_app.conf.beat_schedule = {
    "cleanup-expired-sessions-hourly": {
        "task": "app.cron.scheduler.cleanup_expired_sessions",
        "schedule": crontab(minute=0),  # every hour on the hour
    },
    "send-daily-digest": {
        "task": "app.cron.scheduler.send_daily_digest",
        "schedule": crontab(hour=8, minute=0),  # 08:00 UTC daily
    },
    "purge-old-posts-weekly": {
        "task": "app.cron.scheduler.purge_old_posts",
        "schedule": crontab(day_of_week="sun", hour=3, minute=30),
    },
}
