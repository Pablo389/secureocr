from apps.worker.celery_app import celery_app
from apps.worker.pipelines.stage_runner import run_stage
from core.db.models.enums import JobStage
from core.services.ocr_service import run_ocr_layout

@celery_app.task(
    bind=True,
    name="apps.worker.tasks.ocr_layout.ocr_layout_task",
    max_retries=3,
    default_retry_delay=5,
)
def ocr_layout_task(self, document_id: str, job_id: str) -> None:
    def _work(doc_id: str, _job_id: str) -> None:
        run_ocr_layout(doc_id)

    try:
        run_stage(document_id, job_id, JobStage.OCR, _work)
    except Exception as exc:
        raise self.retry(exc=exc)
