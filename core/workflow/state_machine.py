from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from core.db.models.enums import JobStatus, DocumentStatus, JobEvent, DocumentEvent
from core.db.models.job import Job
from core.db.models.document import Document


_JOB_TRANSITIONS: dict[tuple[JobStatus, JobEvent], JobStatus] = {
    (JobStatus.QUEUED, JobEvent.START): JobStatus.RUNNING,
    (JobStatus.QUEUED, JobEvent.FAIL): JobStatus.FAILED,
    (JobStatus.FAILED, JobEvent.START): JobStatus.RUNNING,
    (JobStatus.RUNNING, JobEvent.SUCCEED): JobStatus.SUCCEEDED,
    (JobStatus.RUNNING, JobEvent.FAIL): JobStatus.FAILED,
    (JobStatus.FAILED, JobEvent.FAIL): JobStatus.FAILED, # Allow retrying failed jobs
}

_DOCUMENT_TRANSITIONS: dict[tuple[DocumentStatus, DocumentEvent], DocumentStatus] = {
    (DocumentStatus.PENDING, DocumentEvent.START): DocumentStatus.PROCESSING,
    (DocumentStatus.FAILED, DocumentEvent.START): DocumentStatus.PROCESSING,
    (DocumentStatus.PROCESSING, DocumentEvent.START): DocumentStatus.PROCESSING, # Allow multiple stages to start without completing the document
    (DocumentStatus.PROCESSING, DocumentEvent.FAIL): DocumentStatus.FAILED,
    (DocumentStatus.PROCESSING, DocumentEvent.COMPLETE): DocumentStatus.COMPLETED,
    (DocumentStatus.PROCESSING, DocumentEvent.NEEDS_REVIEW): DocumentStatus.NEEDS_REVIEW,
}

def transition_job(job: Job, event: JobEvent, error: str | None = None) -> None:
    key = (job.status, event)
    if key not in _JOB_TRANSITIONS:
        raise ValueError(f"Invalid job transition: {job.status} -> {event}")

    now = datetime.now(timezone.utc)
    next_status = _JOB_TRANSITIONS[key]
    job.status = next_status

    if event == JobEvent.START:
        job.attempt_count += 1
        job.started_at = now
        job.last_error = None # Shouldn't we mantain errorhistory?
    elif event == JobEvent.SUCCEED:
        job.finished_at = now
    elif event == JobEvent.FAIL:
        job.finished_at = now
        job.last_error = error

def transition_document(doc: Document, event: DocumentEvent) -> None:
    key = (doc.status, event)
    if key not in _DOCUMENT_TRANSITIONS:
        raise ValueError(f"Invalid document transition: {doc.status} -> {event}")
    doc.status = _DOCUMENT_TRANSITIONS[key]
