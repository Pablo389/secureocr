from apps.worker.celery_app import celery_app
from apps.worker.pipelines.stage_runner import run_stage
from core.db.models.enums import JobStage, DocumentEvent
from core.services.export_service import run_export
from core.db.session import SessionLocal
from core.db.models.document import Document
from core.workflow.state_machine import transition_document

@celery_app.task(
    bind=True,
    name="apps.worker.tasks.export.export_task",
    max_retries=3,
    default_retry_delay=5,
)
def export_task(self, document_id: str, job_id: str) -> None:
    def _work(doc_id: str, _job_id: str) -> None:
        _, needs_review = run_export(doc_id)
        if not needs_review:
            with SessionLocal() as db:
                with db.begin():
                    doc = db.get(Document, doc_id)
                    if doc and doc.status != None:
                        transition_document(doc, DocumentEvent.COMPLETE)

    try:
        run_stage(document_id, job_id, JobStage.EXPORT, _work)
    except Exception as exc:
        raise self.retry(exc=exc)
