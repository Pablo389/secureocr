# core/repositories/job_repo.py
from sqlalchemy.orm import Session
from sqlalchemy import select
from core.db.models.job import Job

class JobRepo:
    def __init__(self, db: Session):
        self.db = db

    def create(self, job: Job) -> Job:
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def latest_for_document(self, document_id: str) -> Job | None:
        stmt = select(Job).where(Job.document_id == document_id).order_by(Job.created_at.desc()).limit(1)
        return self.db.execute(stmt).scalars().first()
