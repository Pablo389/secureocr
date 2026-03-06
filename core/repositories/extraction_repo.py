from sqlalchemy.orm import Session
from sqlalchemy import select
from core.db.models.extraction import Extraction


class ExtractionRepo:
    def __init__(self, db: Session):
        self.db = db

    def create(self, extraction: Extraction) -> Extraction:
        self.db.add(extraction)
        self.db.flush()
        self.db.refresh(extraction)
        return extraction

    def get_by_document(self, document_id: str) -> Extraction | None:
        stmt = select(Extraction).where(Extraction.document_id == document_id)
        return self.db.execute(stmt).scalars().first()

    def update_for_document(self, document_id: str, **fields) -> Extraction | None:
        extraction = self.get_by_document(document_id)
        if extraction is None:
            return None
        for key, value in fields.items():
            setattr(extraction, key, value)
        self.db.flush()
        self.db.refresh(extraction)
        return extraction
