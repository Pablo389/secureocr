CELERY_TASK_ROUTES = {
    "apps.worker.tasks.ingest.ingest_task": {"queue": "ingest"},
}
