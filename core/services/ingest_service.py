from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import pymupdf as fitz

from core.config import settings
from core.storage.paths import (
    original_object_key,
    page_object_key,
    ingest_manifest_key,
    embedded_text_key,
)
from core.storage.s3_client import get_s3_client, get_bytes, upload_bytes, build_s3_uri
from core.utils.hashing import sha256_bytes
from core.utils.filetype import AllowedFileType

@dataclass
class IngestResult:
    page_count: int
    has_any_embedded_text: bool
    manifest_uri: str

def _detect_has_text(text: str, min_chars: int = 20) -> bool:
    stripped = "".join(text.split())
    return len(stripped) >= min_chars

def _render_page_to_png(doc: fitz.Document, page_index: int, dpi: int) -> tuple[bytes, int, int]:
    page = doc.load_page(page_index)
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    return pix.tobytes("png"), pix.width, pix.height

def _extract_page_text(doc: fitz.Document, page_index: int) -> str:
    page = doc.load_page(page_index)
    return page.get_text("text") or ""

def ingest_document(
    *,
    document_id: str,
    file_type: AllowedFileType,
    dpi: int = 250,
    store_embedded_text: bool = True,
) -> IngestResult:
    client = get_s3_client()
    original_key = original_object_key(document_id, file_type)
    pdf_bytes = get_bytes(client, settings.S3_BUCKET, original_key)

    if file_type != "pdf":
        # For now, treat non-PDFs as single-page images and store as-is.
        page_key = page_object_key(document_id, 1, ext=file_type)
        upload_bytes(client, settings.S3_BUCKET, page_key, pdf_bytes, content_type=f"image/{file_type}")
        manifest = {
            "document_id": document_id,
            "source": {
                "type": file_type,
                "original_uri": build_s3_uri(settings.S3_BUCKET, original_key),
                "sha256": sha256_bytes(pdf_bytes),
            },
            "page_count": 1,
            "render": {"dpi": None, "format": file_type},
            "has_any_embedded_text": False,
            "pages": [
                {
                    "page": 1,
                    "uri": build_s3_uri(settings.S3_BUCKET, page_key),
                    "width": None,
                    "height": None,
                    "has_embedded_text": False,
                }
            ],
        }
        manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
        manifest_key = ingest_manifest_key(document_id)
        upload_bytes(client, settings.S3_BUCKET, manifest_key, manifest_bytes, content_type="application/json")
        return IngestResult(
            page_count=1,
            has_any_embedded_text=False,
            manifest_uri=build_s3_uri(settings.S3_BUCKET, manifest_key),
        )

    pdf = fitz.open(stream=pdf_bytes, filetype="pdf")
    page_count = pdf.page_count
    pages: list[dict[str, Any]] = []
    embedded_pages_text: list[dict[str, Any]] = []
    any_embedded_text = False

    for i in range(page_count):
        page_num = i + 1
        png_bytes, width, height = _render_page_to_png(pdf, i, dpi=dpi)
        page_key = page_object_key(document_id, page_num, ext="png")
        upload_bytes(client, settings.S3_BUCKET, page_key, png_bytes, content_type="image/png")

        text = _extract_page_text(pdf, i)
        has_text = _detect_has_text(text)
        any_embedded_text = any_embedded_text or has_text

        pages.append(
            {
                "page": page_num,
                "uri": build_s3_uri(settings.S3_BUCKET, page_key),
                "width": width,
                "height": height,
                "has_embedded_text": has_text,
            }
        )

        if store_embedded_text and has_text:
            embedded_pages_text.append({"page": page_num, "text": text})

    manifest = {
        "document_id": document_id,
        "source": {
            "type": "pdf",
            "original_uri": build_s3_uri(settings.S3_BUCKET, original_key),
            "sha256": sha256_bytes(pdf_bytes),
        },
        "page_count": page_count,
        "render": {"dpi": dpi, "format": "png"},
        "has_any_embedded_text": any_embedded_text,
        "pages": pages,
    }

    manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
    manifest_key = ingest_manifest_key(document_id)
    upload_bytes(client, settings.S3_BUCKET, manifest_key, manifest_bytes, content_type="application/json")

    if store_embedded_text and embedded_pages_text:
        embedded_payload = {"document_id": document_id, "pages": embedded_pages_text}
        embedded_bytes = json.dumps(embedded_payload, ensure_ascii=False, indent=2).encode("utf-8")
        upload_bytes(
            client,
            settings.S3_BUCKET,
            embedded_text_key(document_id),
            embedded_bytes,
            content_type="application/json",
        )

    return IngestResult(
        page_count=page_count,
        has_any_embedded_text=any_embedded_text,
        manifest_uri=build_s3_uri(settings.S3_BUCKET, manifest_key),
    )
