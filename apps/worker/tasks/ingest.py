from urllib.parse import urlparse

from apps.worker.celery_app import celery_app
from apps.worker.pipelines.stage_runner import run_stage
from core.db.session import SessionLocal
from core.db.models.document import Document
from core.storage.s3_client import get_s3_client
from core.config import settings
from core.db.models.enums import JobStage

@celery_app.task(
    bind=True,
    name="apps.worker.tasks.ingest.ingest_task",
    max_retries=3,
    default_retry_delay=5,
)
def ingest_task(self, document_id: str, job_id: str) -> None:
    def _work(doc_id: str, _job_id: str) -> None:
        db = SessionLocal()
        try:
            doc = db.get(Document, doc_id)
            if not doc or not doc.storage_uri_original:
                raise RuntimeError("Missing storage_uri_original")
            parsed = urlparse(doc.storage_uri_original)
            key = parsed.path.lstrip("/")
            client = get_s3_client()
            client.head_object(Bucket=settings.S3_BUCKET, Key=key)
        finally:
            db.close()

    try:
        run_stage(document_id, job_id, JobStage.INGEST, _work)
    except Exception as exc:
        raise self.retry(exc=exc)
