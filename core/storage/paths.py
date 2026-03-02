# core/storage/paths.py
from core.utils.filetype import AllowedFileType

def original_object_key(document_id: str, file_type: AllowedFileType) -> str:
    return f"docs/{document_id}/original.{file_type}"

def page_object_key(document_id: str, page_num_1based: int, ext: AllowedFileType = "png") -> str:
    return f"docs/{document_id}/pages/page_{page_num_1based:03d}.{ext}"

def ingest_manifest_key(document_id: str) -> str:
    return f"docs/{document_id}/artifacts/ingest_manifest.json"

def embedded_text_key(document_id: str) -> str:
    return f"docs/{document_id}/artifacts/embedded_text.json"

def ocr_layout_key(document_id: str) -> str:
    return f"docs/{document_id}/artifacts/ocr_layout.json"

def extraction_key(document_id: str) -> str:
    return f"docs/{document_id}/outputs/extraction.json"

def validated_key(document_id: str) -> str:
    return f"docs/{document_id}/outputs/validated.json"

def validation_report_key(document_id: str) -> str:
    return f"docs/{document_id}/artifacts/validation_report.json"

def final_json_path(document_id: str) -> str:
    return f"docs/{document_id}/outputs/final.json"
