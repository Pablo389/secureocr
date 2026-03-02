import json

import json

from apps.worker.celery_app import celery_app
from apps.worker.pipelines.stage_runner import run_stage
from core.db.models.enums import JobStage, DocumentEvent
from core.config import settings
from core.storage.s3_client import get_s3_client, get_bytes, upload_bytes
from core.storage.paths import extraction_key, validated_key, validation_report_key
from extractors.bank_statement_v1.models import BankStatementV1
from validators.bank_statement_v1.validator import BankStatementV1Validator
from core.db.session import SessionLocal
from core.db.models.document import Document
from core.workflow.state_machine import transition_document

@celery_app.task(
    bind=True,
    name="apps.worker.tasks.validate.validate_task",
    max_retries=3,
    default_retry_delay=5,
)
def validate_task(self, document_id: str, job_id: str) -> None:
    def _work(doc_id: str, _job_id: str) -> None:
        client = get_s3_client()
        draft_bytes = get_bytes(client, settings.S3_BUCKET, extraction_key(doc_id))
        model = BankStatementV1.model_validate_json(draft_bytes)

        report = BankStatementV1Validator().validate(model)

        validated_bytes = model.model_dump_json().encode("utf-8")
        upload_bytes(client, settings.S3_BUCKET, validated_key(doc_id), validated_bytes, content_type="application/json")

        report_bytes = json.dumps(report.model_dump(), ensure_ascii=False).encode("utf-8")
        upload_bytes(client, settings.S3_BUCKET, validation_report_key(doc_id), report_bytes, content_type="application/json")

        if report.needs_review:
            with SessionLocal() as db:
                with db.begin():
                    doc = db.get(Document, doc_id)
                    if doc:
                        transition_document(doc, DocumentEvent.NEEDS_REVIEW)

    try:
        run_stage(document_id, job_id, JobStage.VALIDATE, _work)
    except Exception as exc:
        raise self.retry(exc=exc)
