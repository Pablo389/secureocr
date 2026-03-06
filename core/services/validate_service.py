from __future__ import annotations

import json

from core.config import settings
from core.storage.s3_client import get_s3_client, get_bytes, upload_bytes, build_s3_uri
from core.storage.paths import extraction_key, validated_key, validation_report_key
from extractors.bank_statement_v1.models import BankStatementV1
from validators.bank_statement_v1.validator import BankStatementV1Validator
from core.db.session import SessionLocal
from core.db.models.document import Document
from core.db.models.extraction import Extraction
from core.repositories.extraction_repo import ExtractionRepo
from core.workflow.state_machine import transition_document
from core.db.models.enums import DocumentEvent


def run_validate(document_id: str) -> bool:
    client = get_s3_client()
    draft_bytes = get_bytes(client, settings.S3_BUCKET, extraction_key(document_id))
    model = BankStatementV1.model_validate_json(draft_bytes)

    report = BankStatementV1Validator().validate(model)

    validated_uri = validated_key(document_id)
    validated_bytes = model.model_dump_json().encode("utf-8")
    upload_bytes(client, settings.S3_BUCKET, validated_uri, validated_bytes, content_type="application/json")

    report_uri = validation_report_key(document_id)
    report_bytes = json.dumps(report.model_dump(), ensure_ascii=False).encode("utf-8")
    upload_bytes(client, settings.S3_BUCKET, report_uri, report_bytes, content_type="application/json")

    with SessionLocal() as db:
        with db.begin():
            repo = ExtractionRepo(db)
            repo.update_for_document(
                document_id,
                schema_id="bank_statement.v1",
                pipeline_version=model.pipeline_version,
                status="VALIDATED",
                needs_review=report.needs_review,
                validated_uri_json=build_s3_uri(settings.S3_BUCKET, validated_uri),
                validation_report_uri=build_s3_uri(settings.S3_BUCKET, report_uri),
            )
            if report.needs_review:
                doc = db.get(Document, document_id)
                if doc:
                    transition_document(doc, DocumentEvent.NEEDS_REVIEW)

    return report.needs_review
