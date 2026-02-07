# core/repositories/document_repo.py
from sqlalchemy.orm import Session
from core.db.models.document import Document

class DocumentRepo:
    def __init__(self, db: Session):
        self.db = db

    def create(self, doc: Document) -> Document:
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return doc

    def get(self, document_id: str) -> Document | None:
        return self.db.get(Document, document_id)
