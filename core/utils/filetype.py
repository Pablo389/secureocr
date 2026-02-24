from typing import Literal

AllowedFileType = Literal["pdf", "png", "jpeg"]

_CONTENT_TYPE_MAP: dict[AllowedFileType, str] = {
    "pdf": "application/pdf",
    "png": "image/png",
    "jpeg": "image/jpeg",
}

def detect_file_type(header: bytes) -> AllowedFileType | None:
    if header.startswith(b"%PDF-"):
        return "pdf"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if header.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    return None

def file_type_to_mime_type(file_type: AllowedFileType) -> str:
    return _CONTENT_TYPE_MAP[file_type]
