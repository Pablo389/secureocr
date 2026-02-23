from core.db.models.enums import JobStage, JobStatus
from core.db.models.job import Job
from core.repositories.job_repo import JobRepo
from apps.worker.celery_app import celery_app

PIPELINE_ORDER = [
    JobStage.INGEST,
    JobStage.OCR,
    JobStage.EXTRACT,
    JobStage.VALIDATE,
    JobStage.EXPORT,
]

TASK_BY_STAGE = {
    JobStage.INGEST: "apps.worker.tasks.ingest.ingest_task",
    JobStage.OCR: "apps.worker.tasks.ocr_layout.ocr_layout_task",
    JobStage.EXTRACT: "apps.worker.tasks.extract.extract_task",
    JobStage.VALIDATE: "apps.worker.tasks.validate.validate_task",
    JobStage.EXPORT: "apps.worker.tasks.export.export_task",
}

QUEUE_BY_STAGE = {
    JobStage.INGEST: "ingest",
    JobStage.OCR: "ocr",
    JobStage.EXTRACT: "extract",
    JobStage.VALIDATE: "validate",
    JobStage.EXPORT: "export",
}

def next_stage(current: JobStage) -> JobStage | None:
    try:
        idx = PIPELINE_ORDER.index(current)
    except ValueError:
        return None
    if idx >= len(PIPELINE_ORDER) - 1:
        return None
    return PIPELINE_ORDER[idx + 1]

def prepare_next_job(db, document_id: str, current_stage: JobStage) -> Job | None:
    stage = next_stage(current_stage)
    if not stage:
        return None
    repo = JobRepo(db)
    job = Job(document_id=document_id, stage=stage, status=JobStatus.QUEUED)
    return repo.create(job)

def enqueue_job_task(stage: JobStage, document_id: str, job_id: str) -> None:
    task = TASK_BY_STAGE[stage]
    queue = QUEUE_BY_STAGE[stage]
    celery_app.send_task(task, args=[document_id, job_id], queue=queue)
