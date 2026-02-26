.PHONY: db api tables psql down logs

# Levanta Postgres, minio y Redis
up:
	docker compose up -d db redis minio

linux-ocr:
	docker compose up -d --build worker-ocr

# Crea tablas (solo cuando la DB está vacía o cambian modelos)
tables:
	uv run python -m scripts.create_tables

# Corre FastAPI
api:
	uv run uvicorn apps.api.main:app --reload

worker:
	SECUREOCR_WORKER_ROLE=general uv run celery -A apps.worker.celery_app:celery_app worker -Q ingest,extract,validate,export,default -l info

worker-ocr:
	SECUREOCR_WORKER_ROLE=ocr uv run celery -A apps.worker.celery_app:celery_app worker -Q ocr -P solo -l info

# Ejecuta tests
test:
	uv run pytest

# Entra a Postgres
psql:
	docker compose exec db psql -U secureocr -d secureocr

# Logs de Postgres
logs:
	docker compose logs -f db

# Apaga contenedores
down:
	docker compose down
