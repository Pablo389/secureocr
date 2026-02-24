from apps.worker.celery_app import celery_app
from apps.worker.pipelines.stage_runner import run_stage
from core.db.models.enums import JobStage
from core.db.session import SessionLocal
from core.db.models.document import Document
from typing import cast, get_args

from core.services.ingest_service import ingest_document
from core.utils.filetype import AllowedFileType

@celery_app.task(
    bind=True,
    name="apps.worker.tasks.ingest.ingest_task",
    max_retries=3,
    default_retry_delay=5,
)
def ingest_task(self, document_id: str, job_id: str) -> None:
    def _work(doc_id: str, _job_id: str) -> None:
        with SessionLocal() as db:
            doc = db.get(Document, doc_id)
            if not doc or not doc.storage_uri_original:
                raise RuntimeError("Missing storage_uri_original")
            file_type = doc.file_type

        allowed = get_args(AllowedFileType)
        if file_type not in allowed:
            raise RuntimeError(f"Unsupported file type: {file_type}")

        ingest_document(document_id=doc_id, file_type=cast(AllowedFileType, file_type))

    try:
        run_stage(document_id, job_id, JobStage.INGEST, _work)
    except Exception as exc:
        raise self.retry(exc=exc)
