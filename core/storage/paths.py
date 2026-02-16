# core/storage/paths.py
from core.utils.filetype import AllowedType, file_type_to_extension

def original_object_key(document_id: str, file_type: AllowedType) -> str:
    ext = file_type_to_extension(file_type)
    return f"docs/{document_id}/original.{ext}"

def final_json_path(document_id: str) -> str:
    return f"docs/{document_id}/outputs/final.json"
