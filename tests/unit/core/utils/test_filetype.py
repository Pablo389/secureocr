from core.utils.filetype import (
    detect_file_type,
    file_type_to_mime_type,
)


def test_detect_file_type_pdf() -> None:
    assert detect_file_type(b"%PDF-1.7\n") == "pdf"


def test_detect_file_type_png() -> None:
    assert detect_file_type(b"\x89PNG\r\n\x1a\n\x00\x00") == "png"


def test_detect_file_type_jpeg() -> None:
    assert detect_file_type(b"\xff\xd8\xff\xe0") == "jpeg"


def test_detect_file_type_unknown() -> None:
    assert detect_file_type(b"not a file") is None


def test_file_type_to_mime_type() -> None:
    assert file_type_to_mime_type("pdf") == "application/pdf"
    assert file_type_to_mime_type("png") == "image/png"
    assert file_type_to_mime_type("jpeg") == "image/jpeg"
