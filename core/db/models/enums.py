from enum import Enum

class DocumentStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class JobStage(str, Enum):
    INGEST = "INGEST"
    OCR = "OCR"
    EXTRACT = "EXTRACT"
    VALIDATE = "VALIDATE"
    EXPORT = "EXPORT"

class JobStatus(str, Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"

class JobEvent(str, Enum):
    START = "START"
    SUCCEED = "SUCCEED"
    FAIL = "FAIL"

class DocumentEvent(str, Enum):
    START = "START"
    COMPLETE = "COMPLETE"
    FAIL = "FAIL"
    NEEDS_REVIEW = "NEEDS_REVIEW"
