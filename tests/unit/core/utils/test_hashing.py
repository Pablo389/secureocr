from core.utils.hashing import sha256_bytes, hashlib


def test_sha256_bytes_known_value() -> None:
    data = b"secureocr"
    assert sha256_bytes(data) == "1bd70af20c359d2deed436a9c9fb5fe06aae7fec65b31c04762a7ddeb0282027"


def test_sha256_bytes_empty() -> None:
    assert sha256_bytes(b"") == hashlib.sha256(b"").hexdigest()


def test_sha256_bytes_different_inputs() -> None:
    assert sha256_bytes(b"a") != sha256_bytes(b"b")


def test_sha256_is_deterministic() -> None:
    data = b"secureocr"
    assert sha256_bytes(data) == sha256_bytes(data)
