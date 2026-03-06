# apps/api/routers/documents.py
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from apps.api.deps import get_db
from apps.api.schemas.document import (
    DocumentCreateResponse,
    DocumentStatusResponse,
    DocumentOutputResponse,
    DocumentJobsResponse,
    JobItem,
)
from core.services.document_service import DocumentService
from core.repositories.document_repo import DocumentRepo
from core.repositories.job_repo import JobRepo
from core.utils.filetype import detect_file_type, file_type_to_mime_type
from core.repositories.extraction_repo import ExtractionRepo
from core.storage.s3_client import get_s3_client, generate_presigned_get
from urllib.parse import urlparse

router = APIRouter(prefix="/documents", tags=["documents"])

@router.post("", response_model=DocumentCreateResponse)
async def create_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    header = await file.read(16)
    file_type = detect_file_type(header)
    if not file_type:
        raise HTTPException(status_code=400, detail="Unsupported or invalid file type")

    await file.seek(0)
    data = await file.read()
    
    svc = DocumentService(db)
    res = svc.create_document(
        file_bytes=data,
        file_type=file_type,
        mime_type=file_type_to_mime_type(file_type),
    )
    return res

@router.get("/{document_id}", response_model=DocumentStatusResponse)
def get_document_status(document_id: str, db: Session = Depends(get_db)):
    doc = DocumentRepo(db).get(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    latest_job = JobRepo(db).latest_for_document(document_id)
    return DocumentStatusResponse(
        document_id=doc.id,
        status=doc.status,
        latest_job_stage=latest_job.stage if latest_job else None,
        latest_job_status=latest_job.status if latest_job else None,
    )


@router.get("/{document_id}/output", response_model=DocumentOutputResponse)
def get_document_output(document_id: str, db: Session = Depends(get_db)):
    doc = DocumentRepo(db).get(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    extraction = ExtractionRepo(db).get_by_document(document_id)
    if not extraction:
        raise HTTPException(status_code=404, detail="Extraction not found")

    final_url = None
    if extraction.output_uri_json:
        parsed = urlparse(extraction.output_uri_json)
        bucket = parsed.netloc
        key = parsed.path.lstrip("/")
        client = get_s3_client()
        final_url = generate_presigned_get(client, bucket, key, expires_in=900)

    return DocumentOutputResponse(
        document_id=document_id,
        needs_review=extraction.needs_review,
        status=extraction.status,
        final_json_url=final_url,
    )


@router.get("/{document_id}/jobs", response_model=DocumentJobsResponse)
def list_document_jobs(document_id: str, db: Session = Depends(get_db)):
    doc = DocumentRepo(db).get(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    jobs = JobRepo(db).list_for_document(document_id)
    return DocumentJobsResponse(
        document_id=document_id,
        jobs=[
            JobItem(
                id=j.id,
                stage=j.stage,
                status=j.status,
                attempt_count=j.attempt_count,
                created_at=j.created_at,
                updated_at=j.updated_at,
            )
            for j in jobs
        ],
    )
