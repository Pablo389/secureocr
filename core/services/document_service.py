# core/services/document_service.py
from sqlalchemy.orm import Session
from core.db.models.document import Document
from core.db.models.job import Job
from core.db.models.enums import DocumentStatus, JobStage, JobStatus
from core.repositories.document_repo import DocumentRepo
from core.repositories.job_repo import JobRepo
from core.utils.hashing import sha256_bytes
from core.storage.paths import original_pdf_path

class DocumentService:
    def __init__(self, db: Session):
        self.db = db
        self.documents = DocumentRepo(db)
        self.jobs = JobRepo(db)

    def create_document(self, file_bytes: bytes, doc_type: str = "unknown") -> dict:
        checksum = sha256_bytes(file_bytes)

        doc = Document(
            doc_type=doc_type,
            status=DocumentStatus.PENDING,
            checksum_sha256=checksum,
            storage_uri_original=original_pdf_path("TEMP"),  # placeholder hasta que tengas id
        )
        doc = self.documents.create(doc)

        # ahora que tenemos doc.id, actualiza el path real (rápido y pragmático)
        doc.storage_uri_original = original_pdf_path(doc.id)
        self.db.commit()
        self.db.refresh(doc)

        job = Job(document_id=doc.id, stage=JobStage.INGEST, status=JobStatus.QUEUED)
        job = self.jobs.create(job)

        # TODO: encolar Celery ingest(doc.id) aquí
        return {"document_id": doc.id, "status": doc.status, "job_id": job.id}
