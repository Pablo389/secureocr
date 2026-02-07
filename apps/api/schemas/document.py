# apps/api/schemas/document.py
from pydantic import BaseModel

class DocumentCreateResponse(BaseModel):
    document_id: str
    status: str
    job_id: str

class DocumentStatusResponse(BaseModel):
    document_id: str
    status: str
    latest_job_stage: str | None = None
    latest_job_status: str | None = None
