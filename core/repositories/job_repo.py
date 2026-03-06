# core/repositories/job_repo.py
from sqlalchemy.orm import Session
from sqlalchemy import select
from core.db.models.job import Job
from core.workflow.state_machine import transition_job, JobEvent

class JobRepo:
    def __init__(self, db: Session):
        self.db = db

    def create(self, job: Job) -> Job:
        self.db.add(job)
        self.db.flush()
        self.db.refresh(job)
        return job

    def get(self, job_id: str) -> Job | None:
        return self.db.get(Job, job_id)

    def latest_for_document(self, document_id: str) -> Job | None:
        stmt = select(Job).where(Job.document_id == document_id).order_by(Job.created_at.desc()).limit(1)
        return self.db.execute(stmt).scalars().first()

    def list_for_document(self, document_id: str) -> list[Job]:
        stmt = select(Job).where(Job.document_id == document_id).order_by(Job.created_at.asc())
        return list(self.db.execute(stmt).scalars().all())

    def get_for_update(self, job_id: str):
        stmt = (
            select(Job)
            .where(Job.id == job_id)
            .with_for_update()
        )
        return self.db.execute(stmt).scalar_one_or_none()
