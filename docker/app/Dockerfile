# docker/app/Dockerfile
FROM python:3.11-slim

# Avoid Python buffering logs
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# System deps (lightweight; OCR-specific libs stay in worker-ocr image)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install -U uv
COPY pyproject.toml uv.lock /app/
ENV UV_PYTHON=python3.11
RUN uv sync --frozen --no-install-project --python python3.11

COPY . /app

ENV PYTHONPATH=/app

# Default command is API; docker-compose overrides for worker-general
CMD ["uv", "run", "uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
