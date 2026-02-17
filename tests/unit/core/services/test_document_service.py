from __future__ import annotations

from core.db.models.enums import DocumentStatus, JobStage, JobStatus
from core.services import document_service as document_service_module


class FakeSession:
    def __init__(self) -> None:
        self.commits = 0
        self.refreshes: list[object] = []

    def commit(self) -> None:
        self.commits += 1

    def refresh(self, obj: object) -> None:
        self.refreshes.append(obj)


class FakeDocumentRepo:
    def __init__(self, db: FakeSession) -> None:
        self.db = db
        self.created = []

    def create(self, doc):
        if not getattr(doc, "id", None):
            doc.id = "doc-123"
        self.created.append(doc)
        return doc


class FakeJobRepo:
    def __init__(self, db: FakeSession) -> None:
        self.db = db
        self.created = []

    def create(self, job):
        if not getattr(job, "id", None):
            job.id = "job-123"
        self.created.append(job)
        return job


def test_create_document_happy_path(monkeypatch) -> None:
    uploads = []

    def fake_get_s3_client():
        return object()

    def fake_upload_bytes(client, bucket, key, data, content_type=None):
        uploads.append(
            {
                "bucket": bucket,
                "key": key,
                "data": data,
                "content_type": content_type,
            }
        )

    monkeypatch.setattr(document_service_module, "DocumentRepo", FakeDocumentRepo)
    monkeypatch.setattr(document_service_module, "JobRepo", FakeJobRepo)
    monkeypatch.setattr(document_service_module, "get_s3_client", fake_get_s3_client)
    monkeypatch.setattr(document_service_module, "upload_bytes", fake_upload_bytes)
    monkeypatch.setattr(document_service_module.settings, "S3_BUCKET", "bucket-1")

    db = FakeSession()
    service = document_service_module.DocumentService(db)

    result = service.create_document(
        file_bytes=b"payload",
        doc_type="pdf",
        content_type="application/pdf",
    )

    assert result["document_id"] == "doc-123"
    assert result["job_id"] == "job-123"
    assert result["status"] == DocumentStatus.PENDING

    assert db.commits == 1
    assert len(db.refreshes) == 1

    assert len(uploads) == 1
    assert uploads[0] == {
        "bucket": "bucket-1",
        "key": "docs/doc-123/original.pdf",
        "data": b"payload",
        "content_type": "application/pdf",
    }

    created_doc = service.documents.created[0]
    assert created_doc.storage_uri_original == "s3://bucket-1/docs/doc-123/original.pdf"

    created_job = service.jobs.created[0]
    assert created_job.stage == JobStage.INGEST
    assert created_job.status == JobStatus.QUEUED
