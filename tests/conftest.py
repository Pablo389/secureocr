import os
import sys
from pathlib import Path

pytest_plugins = ["tests.fixtures.db"]

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ.setdefault("SECUREOCR_APP_NAME", "secureocr-test")
os.environ.setdefault("SECUREOCR_ENV", "test")
os.environ.setdefault("SECUREOCR_POSTGRES_USER", "secureocr")
os.environ.setdefault("SECUREOCR_POSTGRES_PASSWORD", "secureocr")
os.environ.setdefault("SECUREOCR_POSTGRES_DB", "secureocr")
os.environ.setdefault(
    "SECUREOCR_DATABASE_URL",
    "sqlite+pysqlite:///:memory:",
)

os.environ.setdefault("SECUREOCR_S3_ENDPOINT", "http://localhost:9000")
os.environ.setdefault("SECUREOCR_S3_ACCESS_KEY", "minioadmin")
os.environ.setdefault("SECUREOCR_S3_SECRET_KEY", "minioadmin")
os.environ.setdefault("SECUREOCR_S3_BUCKET", "secureocr-test")
os.environ.setdefault("SECUREOCR_S3_REGION", "us-east-1")
os.environ.setdefault("SECUREOCR_S3_SECURE", "false")
