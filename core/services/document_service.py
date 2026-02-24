# core/services/document_service.py
import uuid
from sqlalchemy.orm import Session
from core.db.models.document import Document
from core.db.models.job import Job
from core.db.models.enums import DocumentStatus, JobStage, JobStatus
from core.repositories.document_repo import DocumentRepo
from core.repositories.job_repo import JobRepo
from core.utils.hashing import sha256_bytes
from core.storage.paths import original_object_key
from core.storage.s3_client import get_s3_client, upload_bytes, delete_object, build_s3_uri
from core.config import settings
from core.utils.filetype import AllowedFileType
from apps.worker.celery_app import celery_app

class DocumentService:
    def __init__(self, db: Session):
        self.db = db
        self.documents = DocumentRepo(db)
        self.jobs = JobRepo(db)

    def create_document(
        self,
        file_bytes: bytes,
        file_type: AllowedFileType,
        mime_type: str,
        document_type: str = "unknown",
    ) -> dict:
        checksum = sha256_bytes(file_bytes)

        doc_id = str(uuid.uuid4())
        key = original_object_key(doc_id, file_type)
        client = get_s3_client()
        upload_bytes(client, settings.S3_BUCKET, key, file_bytes, content_type=mime_type)

        try:
            with self.db.begin():
                doc = Document(
                    id=doc_id,
                    document_type=document_type,
                    file_type=file_type,
                    mime_type=mime_type,
                    status=DocumentStatus.PENDING,
                    checksum_sha256=checksum,
                    storage_uri_original=build_s3_uri(settings.S3_BUCKET, key),
                )
                doc = self.documents.create(doc)

                job = Job(document_id=doc.id, stage=JobStage.INGEST, status=JobStatus.QUEUED)
                job = self.jobs.create(job)
        except Exception:
            delete_object(client, settings.S3_BUCKET, key)
            raise

        celery_app.send_task(
            "apps.worker.tasks.ingest.ingest_task",
            args=[doc.id, job.id],
            queue="ingest",
        )
        return {"document_id": doc.id, "status": doc.status, "job_id": job.id}
