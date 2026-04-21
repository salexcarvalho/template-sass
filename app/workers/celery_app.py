from __future__ import annotations

from celery import Celery

from app.core.config import settings

celery = Celery(
    "sass_worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.workers.tasks.notification_tasks",
        "app.workers.tasks.ai_tasks",
        "app.workers.tasks.billing_tasks",
    ],
)

celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_routes={
        "app.workers.tasks.notification_tasks.*": {"queue": "notifications"},
        "app.workers.tasks.ai_tasks.*": {"queue": "ai"},
        "app.workers.tasks.billing_tasks.*": {"queue": "billing"},
    },
    beat_schedule={
        "check-expired-subscriptions": {
            "task": "app.workers.tasks.billing_tasks.check_expired_subscriptions",
            "schedule": 3600.0,  # Every hour
        },
    },
)
