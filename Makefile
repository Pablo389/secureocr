.PHONY: db api tables psql down logs

# Levanta Postgres en Docker
db:
	docker compose up -d

# Crea tablas (solo cuando la DB está vacía o cambian modelos)
tables:
	uv run python -m scripts.create_tables

# Corre FastAPI
api:
	uv run uvicorn apps.api.main:app --reload

# Entra a Postgres
psql:
	docker compose exec db psql -U secureocr -d secureocr

# Logs de Postgres
logs:
	docker compose logs -f db

# Apaga contenedores
down:
	docker compose down
