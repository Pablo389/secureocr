# docker/worker-ocr/Dockerfile
FROM python:3.12-slim

# Evita que Python bufee logs
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Dependencias del sistema típicas para CV + runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install -U uv
COPY pyproject.toml uv.lock /app/
RUN uv sync --frozen --no-install-project

COPY . /app

ENV PYTHONPATH=/app
ENV SECUREOCR_WORKER_ROLE=ocr

CMD ["uv", "run", "celery", "-A", "apps.worker.celery_app:celery_app", "worker", "-Q", "ocr", "-P", "solo", "-l", "info"]