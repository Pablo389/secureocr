from apps.worker.celery_app import celery_app
from core.db.session import SessionLocal
from core.db.models.enums import JobStatus, DocumentStatus
from core.db.models.job import Job
from core.db.models.document import Document

@celery_app.task(name="apps.worker.tasks.ingest.ingest_task")
def ingest_task(document_id: str, job_id: str) -> None:
    db = SessionLocal()
    try:
        with db.begin():
            job = db.get(Job, job_id)
            doc = db.get(Document, document_id)
            if not job or not doc:
                return
            job.status = JobStatus.RUNNING
            job.attempt_count += 1
            doc.status = DocumentStatus.PROCESSING
    finally:
        db.close()
