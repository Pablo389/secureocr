from __future__ import annotations

import json

from core.config import settings
from core.storage.s3_client import get_s3_client, get_bytes, upload_bytes, build_s3_uri
from core.storage.paths import validated_key, validation_report_key, final_json_key
from extractors.bank_statement_v1.models import BankStatementV1
from extractors.bank_statement_v1.mapper import to_export
from core.db.session import SessionLocal
from core.db.models.extraction import Extraction
from core.repositories.extraction_repo import ExtractionRepo


def run_export(document_id: str) -> tuple[str, bool]:
    client = get_s3_client()

    validated_bytes = get_bytes(client, settings.S3_BUCKET, validated_key(document_id))
    validated = BankStatementV1.model_validate_json(validated_bytes)

    report_bytes = get_bytes(client, settings.S3_BUCKET, validation_report_key(document_id))
    report = json.loads(report_bytes.decode("utf-8"))

    needs_review = bool(report.get("needs_review", False))
    export = to_export(validated, report)

    out_key = final_json_key(document_id)
    out_bytes = export.model_dump_json().encode("utf-8")
    upload_bytes(client, settings.S3_BUCKET, out_key, out_bytes, content_type="application/json")

    with SessionLocal() as db:
        with db.begin():
            repo = ExtractionRepo(db)
            repo.update_for_document(
                document_id,
                schema_id=export.schema_id,
                pipeline_version=export.pipeline_version,
                status="FINAL",
                needs_review=needs_review,
                validated_uri_json=build_s3_uri(settings.S3_BUCKET, validated_key(document_id)),
                output_uri_json=build_s3_uri(settings.S3_BUCKET, out_key),
                validation_report_uri=build_s3_uri(settings.S3_BUCKET, validation_report_key(document_id)),
            )

    return build_s3_uri(settings.S3_BUCKET, out_key), needs_review
