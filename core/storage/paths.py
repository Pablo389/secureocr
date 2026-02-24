# core/storage/paths.py
from core.utils.filetype import AllowedType, file_type_to_extension

def original_object_key(document_id: str, file_type: AllowedType) -> str:
    ext = file_type_to_extension(file_type)
    return f"docs/{document_id}/original.{ext}"

def page_object_key(document_id: str, page_num_1based: int, ext: str = "png") -> str:
    return f"docs/{document_id}/pages/page_{page_num_1based:03d}.{ext}"

def ingest_manifest_key(document_id: str) -> str:
    return f"docs/{document_id}/artifacts/ingest_manifest.json"

def embedded_text_key(document_id: str) -> str:
    return f"docs/{document_id}/artifacts/embedded_text.json"

def final_json_path(document_id: str) -> str:
    return f"docs/{document_id}/outputs/final.json"
