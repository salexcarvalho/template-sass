#!/bin/bash
set -e

echo "==> Running entrypoint with command: $1"

case "$1" in
  api)
    echo "==> Running database migrations..."
    alembic upgrade head
    echo "==> Starting FastAPI application..."
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
    ;;
  worker)
    echo "==> Starting Celery worker..."
    exec celery -A app.workers.celery_app.celery worker \
      --loglevel=info \
      --concurrency=4 \
      --queues=notifications,ai,billing,default
    ;;
  beat)
    echo "==> Starting Celery beat scheduler..."
    exec celery -A app.workers.celery_app.celery beat \
      --loglevel=info \
      --scheduler=celery.beat.PersistentScheduler
    ;;
  migrate)
    echo "==> Running database migrations..."
    exec alembic upgrade head
    ;;
  seed)
    echo "==> Seeding database..."
    exec python scripts/seed_db.py
    ;;
  shell)
    exec bash
    ;;
  *)
    exec "$@"
    ;;
esac
