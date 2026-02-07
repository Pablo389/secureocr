# apps/api/routers/documents.py
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from apps.api.deps import get_db
from apps.api.schemas.document import DocumentCreateResponse, DocumentStatusResponse
from core.services.document_service import DocumentService
from core.repositories.document_repo import DocumentRepo
from core.repositories.job_repo import JobRepo

router = APIRouter(prefix="/documents", tags=["documents"])

@router.post("", response_model=DocumentCreateResponse)
async def create_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if file.content_type not in ("application/pdf", "image/png", "image/jpeg"):
        raise HTTPException(status_code=400, detail="Unsupported file type")

    data = await file.read()
    svc = DocumentService(db)
    res = svc.create_document(file_bytes=data, doc_type="unknown")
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
