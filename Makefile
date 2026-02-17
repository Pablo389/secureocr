.PHONY: db api tables psql down logs

# Levanta Postgres y MiniO en Docker
up:
	docker compose up -d

# Crea tablas (solo cuando la DB está vacía o cambian modelos)
tables:
	uv run python -m scripts.create_tables

# Corre FastAPI
api:
	uv run uvicorn apps.api.main:app --reload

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
