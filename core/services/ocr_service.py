from __future__ import annotations

import json
from typing import Any

from core.config import settings
from core.storage.s3_client import get_s3_client, get_bytes, upload_bytes
from core.storage.paths import ingest_manifest_key, ocr_layout_key
from ocr.paddle.engine import PaddleOcrEngine

def _avg_conf(lines: list[dict[str, Any]]) -> float:
    if not lines:
        return 0.0
    return sum(line.get("conf", 0.0) for line in lines) / len(lines)

def run_ocr_layout(document_id: str) -> str:
    client = get_s3_client()
    manifest_bytes = get_bytes(client, settings.S3_BUCKET, ingest_manifest_key(document_id))
    manifest = json.loads(manifest_bytes.decode("utf-8"))

    engine = PaddleOcrEngine()

    pages_out: list[dict[str, Any]] = []
    for page in manifest.get("pages", []):
        page_uri = page["uri"]
        page_key = page_uri.replace(f"s3://{settings.S3_BUCKET}/", "")
        image_bytes = get_bytes(client, settings.S3_BUCKET, page_key)
        lines = engine.ocr_page(image_bytes)

        page_lines = [
            {"text": l.text, "bbox": l.bbox, "conf": l.conf} for l in lines
        ]
        pages_out.append(
            {
                "page": page["page"],
                "width": page.get("width"),
                "height": page.get("height"),
                "avg_conf": _avg_conf(page_lines),
                "lines": page_lines,
            }
        )

    output = {
        "document_id": document_id,
        "engine": {"ocr": "paddleocr", "layout": None},
        "pages": pages_out,
    }

    out_bytes = json.dumps(output, ensure_ascii=False).encode("utf-8")
    out_key = ocr_layout_key(document_id)
    upload_bytes(client, settings.S3_BUCKET, out_key, out_bytes, content_type="application/json")
    return out_key
