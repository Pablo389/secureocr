from __future__ import annotations

from sqlalchemy import select

from core.db.models.document import Document
from core.db.models.enums import DocumentStatus, JobStage, JobStatus
from core.db.models.job import Job
from core.services import document_service as document_service_module


def test_create_document_happy_path(monkeypatch, db_session) -> None:
    uploads = []
    deletes = []
    tasks = []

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

    def fake_delete_object(client, bucket, key):
        deletes.append({"bucket": bucket, "key": key})

    def fake_send_task(name, args, queue):
        tasks.append({"name": name, "args": args, "queue": queue})

    monkeypatch.setattr(document_service_module, "get_s3_client", fake_get_s3_client)
    monkeypatch.setattr(document_service_module, "upload_bytes", fake_upload_bytes)
    monkeypatch.setattr(document_service_module, "delete_object", fake_delete_object)
    monkeypatch.setattr(document_service_module.settings, "S3_BUCKET", "bucket-1")
    monkeypatch.setattr(document_service_module.uuid, "uuid4", lambda: "doc-123")
    monkeypatch.setattr(document_service_module.celery_app, "send_task", fake_send_task)

    service = document_service_module.DocumentService(db_session)

    result = service.create_document(
        file_bytes=b"payload",
        file_type="pdf",
        mime_type="application/pdf",
        document_type="invoice",
    )

    assert result["document_id"] == "doc-123"
    assert result["status"] == DocumentStatus.PENDING

    assert len(uploads) == 1
    assert uploads[0] == {
        "bucket": "bucket-1",
        "key": "docs/doc-123/original.pdf",
        "data": b"payload",
        "content_type": "application/pdf",
    }
    assert deletes == []
    assert tasks == [
        {
            "name": "apps.worker.tasks.ingest.ingest_task",
            "args": ["doc-123", result["job_id"]],
            "queue": "ingest",
        }
    ]

    created_doc = db_session.get(Document, "doc-123")
    assert created_doc is not None
    assert created_doc.document_type == "invoice"
    assert created_doc.file_type == "pdf"
    assert created_doc.mime_type == "application/pdf"
    assert created_doc.storage_uri_original == "s3://bucket-1/docs/doc-123/original.pdf"

    created_job = db_session.execute(select(Job)).scalars().first()
    assert created_job is not None
    assert created_job.document_id == "doc-123"
    assert created_job.stage == JobStage.INGEST
    assert created_job.status == JobStatus.QUEUED
    assert result["job_id"] == created_job.id


def test_create_document_failure_deletes_s3(monkeypatch, db_session) -> None:
    uploads = []
    deletes = []
    tasks = []

    def fake_get_s3_client():
        return object()

    def fake_upload_bytes(client, bucket, key, data, content_type=None):
        uploads.append({"bucket": bucket, "key": key})

    def fake_delete_object(client, bucket, key):
        deletes.append({"bucket": bucket, "key": key})

    def fake_send_task(name, args, queue):
        tasks.append({"name": name, "args": args, "queue": queue})

    class FailingJobRepo:
        def __init__(self, db) -> None:
            self.db = db

        def create(self, job):
            raise RuntimeError("db failure")

    monkeypatch.setattr(document_service_module, "JobRepo", FailingJobRepo)
    monkeypatch.setattr(document_service_module, "get_s3_client", fake_get_s3_client)
    monkeypatch.setattr(document_service_module, "upload_bytes", fake_upload_bytes)
    monkeypatch.setattr(document_service_module, "delete_object", fake_delete_object)
    monkeypatch.setattr(document_service_module.settings, "S3_BUCKET", "bucket-1")
    monkeypatch.setattr(document_service_module.uuid, "uuid4", lambda: "doc-123")
    monkeypatch.setattr(document_service_module.celery_app, "send_task", fake_send_task)

    service = document_service_module.DocumentService(db_session)

    try:
        service.create_document(
            file_bytes=b"payload",
            file_type="pdf",
            mime_type="application/pdf",
            document_type="invoice",
        )
    except RuntimeError:
        pass
    else:
        raise AssertionError("Expected RuntimeError to be raised")

    assert uploads == [{"bucket": "bucket-1", "key": "docs/doc-123/original.pdf"}]
    assert deletes == [{"bucket": "bucket-1", "key": "docs/doc-123/original.pdf"}]
    assert tasks == []

    assert db_session.get(Document, "doc-123") is None
