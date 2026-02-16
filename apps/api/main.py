# apps/api/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from core.config import settings

from apps.api.routers.health import router as health_router
from apps.api.routers.documents import router as documents_router
from core.storage.s3_client import ensure_bucket_once

@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_bucket_once()
    yield

app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.include_router(health_router)
app.include_router(documents_router)
