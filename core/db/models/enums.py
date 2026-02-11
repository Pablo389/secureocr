from enum import Enum

class DocumentStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class JobStage(str, Enum):
    INGEST = "INGEST"
    OCR = "OCR"
    EXTRACT = "EXTRACT"
    VALIDATE = "VALIDATE"
    OUTPUT = "OUTPUT"

class JobStatus(str, Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
