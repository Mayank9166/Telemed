.PHONY: help dev down build clean logs test migrate seed

help:
	@echo "Telemedicine Appointment Scheduler - Available commands:"
	@echo "  make dev         - Start development environment"
	@echo "  make down        - Stop all services"
	@echo "  make build       - Rebuild all containers"
	@echo "  make clean       - Stop and remove all containers, volumes"
	@echo "  make logs        - View logs from all services"
	@echo "  make logs-api    - View API logs"
	@echo "  make logs-frontend - View frontend logs"
	@echo "  make test        - Run all tests"
	@echo "  make test-backend - Run backend tests"
	@echo "  make test-frontend - Run frontend tests"
	@echo "  make migrate     - Run database migrations"
	@echo "  make seed        - Seed database with demo data"
	@echo "  make shell-api   - Access API container shell"
	@echo "  make shell-db    - Access PostgreSQL shell"

dev:
	podman-compose up --build

down:
	podman-compose down

build:
	podman-compose build

clean:
	podman-compose down -v

logs:
	docker compose logs -f

logs-api:
	docker compose logs -f api

logs-frontend:
	docker compose logs -f frontend

test: test-backend test-frontend

test-backend:
	podman-compose exec api pytest

test-frontend:
	podman-compose exec frontend npm test

migrate:
	podman-compose exec api alembic upgrade head

seed:
	podman-compose exec api python -m scripts.seed_data

shell-api:
	podman-compose exec api bash

shell-db:
	podman-compose exec db psql -U telemed -d telemed_db

format-backend:
	podman-compose exec api black app/ tests/
	podman-compose exec api isort app/ tests/

lint-backend:
	podman-compose exec api ruff app/ tests/

lint-frontend:
	podman-compose exec frontend npm run lint
