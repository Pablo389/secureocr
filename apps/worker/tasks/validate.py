from apps.worker.celery_app import celery_app
from apps.worker.pipelines.stage_runner import run_stage
from core.db.models.enums import JobStage

@celery_app.task(
    bind=True,
    name="apps.worker.tasks.validate.validate_task",
    max_retries=3,
    default_retry_delay=5,
)
def validate_task(self, document_id: str, job_id: str) -> None:
    def _work(_doc_id: str, _job_id: str) -> None:
        return

    try:
        run_stage(document_id, job_id, JobStage.VALIDATE, _work)
    except Exception as exc:
        raise self.retry(exc=exc)
