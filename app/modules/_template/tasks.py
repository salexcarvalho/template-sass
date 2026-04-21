"""
Module: {{MODULE_NAME}}
Celery tasks — async background jobs for this module.
"""
from __future__ import annotations

from app.workers.celery_app import celery


# @celery.task(name="{{module}}_tasks.my_task")
# def my_background_task(entity_id: str) -> dict:
#     ...
