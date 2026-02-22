from __future__ import annotations

from typing import Callable
from core.db.session import SessionLocal
from core.repositories.job_repo import JobRepo
from core.repositories.document_repo import DocumentRepo
from core.db.models.enums import JobStatus, DocumentStatus
from core.db.models.job import Job
from core.db.models.document import Document
from core.workflow.state_machine import transition_document, transition_job, JobEvent, DocumentEvent

def run_stage(document_id: str, job_id: str, work: Callable[[str, str], None]) -> None:
    db = SessionLocal()
    job_repo = JobRepo(db)
    doc_repo = DocumentRepo(db)

    try:
        with db.begin():
            job = job_repo.get_for_update(job_id)
            doc = doc_repo.get_for_update(document_id)

            if not job or not doc:
                return

            if job.status == JobStatus.SUCCEEDED:
                return
            if job.status == JobStatus.RUNNING:
                return

            transition_job(job, JobEvent.START)
            transition_document(doc, DocumentEvent.START)

        work(document_id, job_id)

        with db.begin():
            job = job_repo.get_for_update(job_id)
            doc = doc_repo.get_for_update(document_id)
            if not job or not doc:
                return

            if job.status == JobStatus.SUCCEEDED:
                return

            transition_job(job, JobEvent.SUCCEED)

    except Exception as exc:
        with db.begin():
            job = job_repo.get_for_update(job_id)
            doc = doc_repo.get_for_update(document_id)
            if job:
                transition_job(job, JobEvent.FAIL, error=str(exc))
            if doc and doc.status == DocumentStatus.PROCESSING:
                transition_document(doc, DocumentEvent.FAIL)
        raise

    finally:
        db.close()
