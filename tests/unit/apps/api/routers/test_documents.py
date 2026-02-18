from fastapi.testclient import TestClient

import apps.api.main as main
import apps.api.routers.documents as documents_router


def test_create_document_missing_file(monkeypatch) -> None:
    monkeypatch.setattr(main, "ensure_bucket_once", lambda: None)

    client = TestClient(main.app)
    response = client.post("/documents")

    assert response.status_code == 422


def test_create_document_invalid_file_type(monkeypatch) -> None:
    monkeypatch.setattr(main, "ensure_bucket_once", lambda: None)

    client = TestClient(main.app)
    response = client.post(
        "/documents",
        files={"file": ("note.txt", b"hello", "text/plain")},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Unsupported or invalid file type"}


def test_get_document_status_not_found(monkeypatch) -> None:
    monkeypatch.setattr(main, "ensure_bucket_once", lambda: None)

    class FakeDocumentRepo:
        def __init__(self, db) -> None:
            self.db = db

        def get(self, document_id: str):
            return None

    monkeypatch.setattr(documents_router, "DocumentRepo", FakeDocumentRepo)

    client = TestClient(main.app)
    response = client.get("/documents/doc-missing")

    assert response.status_code == 404
    assert response.json() == {"detail": "Document not found"}
