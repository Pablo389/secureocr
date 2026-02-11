# apps/api/schemas/document.py
from pydantic import BaseModel
from core.db.models.enums import DocumentStatus, JobStage, JobStatus

class DocumentCreateResponse(BaseModel):
    document_id: str
    status: DocumentStatus
    job_id: str

class DocumentStatusResponse(BaseModel):
    document_id: str
    status: DocumentStatus
    latest_job_stage: JobStage | None = None
    latest_job_status: JobStatus | None = None
