# docker/worker-ocr/Dockerfile
FROM python:3.11-slim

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
    libgomp1 \
    libgfortran5 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install -U uv
COPY pyproject.toml uv.lock /app/
ENV UV_PYTHON=python3.11
RUN uv sync --frozen --no-install-project --python python3.11

COPY . /app

ENV PYTHONPATH=/app
ENV SECUREOCR_WORKER_ROLE=ocr
ENV OMP_NUM_THREADS=1
ENV MKL_NUM_THREADS=1
ENV KMP_BLOCKTIME=0
ENV FLAGS_use_mkldnn=0

CMD ["uv", "run", "celery", "-A", "apps.worker.celery_app:celery_app", "worker", "-Q", "ocr", "-P", "solo", "-l", "info"]
