CELERY_TASK_ROUTES = {
    "apps.worker.tasks.ingest.ingest_task": {"queue": "ingest"},
    "apps.worker.tasks.ocr_layout.ocr_layout_task": {"queue": "ocr"},
    "apps.worker.tasks.extract.extract_task": {"queue": "extract"},
    "apps.worker.tasks.validate.validate_task": {"queue": "validate"},
    "apps.worker.tasks.export.export_task": {"queue": "export"},
}
