from __future__ import annotations

import json

from core.config import settings
from core.storage.s3_client import get_s3_client, get_bytes, upload_bytes, build_s3_uri
from core.storage.paths import ocr_layout_key, extraction_key
from extractors.bank_statement_v1.extractor import BankStatementExtractor
from core.db.session import SessionLocal
from core.db.models.extraction import Extraction
from core.repositories.extraction_repo import ExtractionRepo

def run_extract(document_id: str) -> str:
    client = get_s3_client()
    ocr_bytes = get_bytes(client, settings.S3_BUCKET, ocr_layout_key(document_id))
    ocr_layout = json.loads(ocr_bytes.decode("utf-8"))

    extractor = BankStatementExtractor()
    result = extractor.extract(document_id=document_id, ocr_layout=ocr_layout)
    payload = result.model_dump()

    out_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    out_key = extraction_key(document_id)
    upload_bytes(client, settings.S3_BUCKET, out_key, out_bytes, content_type="application/json")

    with SessionLocal() as db:
        with db.begin():
            repo = ExtractionRepo(db)
            repo.create(
                Extraction(
                    document_id=document_id,
                    schema_id="bank_statement.v1",
                    pipeline_version=result.pipeline_version,
                    status="DRAFT",
                    needs_review=False,
                    validated_uri_json=build_s3_uri(settings.S3_BUCKET, out_key),
                )
            )
    return out_key
