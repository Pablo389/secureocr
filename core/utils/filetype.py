from typing import Literal

AllowedType = Literal["pdf", "png", "jpeg"]

_CONTENT_TYPE_MAP: dict[AllowedType, str] = {
    "pdf": "application/pdf",
    "png": "image/png",
    "jpeg": "image/jpeg",
}

_EXTENSION_MAP: dict[AllowedType, str] = {
    "pdf": "pdf",
    "png": "png",
    "jpeg": "jpeg",
}

def detect_file_type(header: bytes) -> AllowedType | None:
    if header.startswith(b"%PDF-"):
        return "pdf"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if header.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    return None

def file_type_to_content_type(file_type: AllowedType) -> str:
    return _CONTENT_TYPE_MAP[file_type]

def file_type_to_extension(file_type: AllowedType) -> str:
    return _EXTENSION_MAP[file_type]
