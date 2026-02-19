from celery import Celery
from core.config import settings
from core.queue.celery_routes import CELERY_TASK_ROUTES

celery_app = Celery(
    "secureocr",
    broker=settings.REDIS_BROKER_URL,
)

celery_app.conf.task_routes = CELERY_TASK_ROUTES
celery_app.conf.task_default_queue = "default"
celery_app.autodiscover_tasks(["apps.worker.tasks"])
