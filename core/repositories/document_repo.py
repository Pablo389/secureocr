# core/repositories/document_repo.py
from sqlalchemy.orm import Session
from sqlalchemy import select
from core.db.models.document import Document

class DocumentRepo:
    def __init__(self, db: Session):
        self.db = db

    def create(self, doc: Document) -> Document:
        self.db.add(doc)
        self.db.flush()
        self.db.refresh(doc)
        return doc

    def get(self, document_id: str) -> Document | None:
        return self.db.get(Document, document_id)
    
    def get_for_update(self, document_id: str):
        stmt = (
            select(Document)
            .where(Document.id == document_id)
            .with_for_update()
        )
        return self.db.execute(stmt).scalar_one_or_none()
