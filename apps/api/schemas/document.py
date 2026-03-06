# apps/api/schemas/document.py
from pydantic import BaseModel
from datetime import datetime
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


class DocumentOutputResponse(BaseModel):
    document_id: str
    needs_review: bool
    status: str
    final_json_url: str | None = None


class JobItem(BaseModel):
    id: str
    stage: JobStage
    status: JobStatus
    attempt_count: int
    created_at: datetime
    updated_at: datetime


class DocumentJobsResponse(BaseModel):
    document_id: str
    jobs: list[JobItem]
