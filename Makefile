.PHONY: flow core-up core-down app-build app-up app-down app-remove ocr-build ocr-up ocr-down ocr-remove tables test psql logs down

# ---- Suggested local flow (containerized) ----

# Start core dependencies (db, redis, minio)
core-up:
	docker compose up -d db redis minio

# Stop core dependencies
core-down:
	docker compose stop db redis minio

# Build shared app image used by api + worker-general
app-build:
	docker compose build api worker-general

# Run app containers (api + worker-general)
app-up:
	docker compose up -d api worker-general

# Stop app containers (api + worker-general)
app-down:
	docker compose stop api worker-general

# Remove app containers (api + worker-general)
app-remove:
	docker compose rm -f api worker-general

# Build OCR worker image
ocr-build:
	docker compose build worker-ocr

# Run OCR worker container
ocr-up:
	docker compose up -d worker-ocr

# Stop OCR worker container
ocr-down:
	docker compose stop worker-ocr

# Remove OCR worker container
ocr-remove:
	docker compose rm -f worker-ocr

# ---- Utilities ----

# Create tables (only when DB is empty or models changed)
tables:
	uv run python -m scripts.create_tables

# Run tests
test:
	uv run pytest

# Enter Postgres
psql:
	docker compose exec db psql -U secureocr -d secureocr

# Logs (db)
logs:
	docker compose logs -f db

# Full teardown (all containers)
down:
	docker compose down

# Full local flow (core + app + ocr)
flow:
	$(MAKE) core-up
	$(MAKE) app-build
	$(MAKE) app-up
	$(MAKE) ocr-build
	$(MAKE) ocr-up
