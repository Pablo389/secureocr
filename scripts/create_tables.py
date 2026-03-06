# scripts/create_tables.py
from core.db.session import engine
from core.db.base import Base

# importa modelos para que SQLAlchemy los registre
from core.db.models.document import Document  # noqa: F401
from core.db.models.job import Job  # noqa: F401
from core.db.models.extraction import Extraction  # noqa: F401

Base.metadata.create_all(bind=engine)
print("Tables created.")
