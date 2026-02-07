# apps/api/main.py
from fastapi import FastAPI
from core.config import settings

from apps.api.routers.health import router as health_router
from apps.api.routers.documents import router as documents_router

app = FastAPI(title=settings.APP_NAME)

app.include_router(health_router)
app.include_router(documents_router)
