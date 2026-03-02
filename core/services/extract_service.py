from __future__ import annotations

import json

from core.config import settings
from core.storage.s3_client import get_s3_client, get_bytes, upload_bytes
from core.storage.paths import ocr_layout_key, extraction_key
from extractors.bank_statement_v1.extractor import BankStatementExtractor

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
    return out_key
