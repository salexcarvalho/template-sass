.PHONY: help install dev up down logs shell migrate seed lint format typecheck test clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies (dev)
	pip install -e ".[dev]"

dev: ## Start dev server with hot reload
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

up: ## Start all services via docker-compose
	docker compose up -d

down: ## Stop all services
	docker compose down

logs: ## Tail docker-compose logs
	docker compose logs -f

shell: ## Open shell in app container
	docker compose exec app bash

migrate: ## Run alembic migrations
	alembic upgrade head

migration: ## Create new migration (usage: make migration MSG="add foo")
	alembic revision --autogenerate -m "$(MSG)"

seed: ## Seed database with initial data
	python scripts/seed_db.py

lint: ## Run ruff linter
	ruff check app

format: ## Format code with ruff
	ruff format app

typecheck: ## Run mypy type checker
	mypy app

test: ## Run test suite
	pytest

test-cov: ## Run tests with coverage HTML report
	pytest --cov=app --cov-report=html

clean: ## Clean up generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; \
	find . -name "*.pyc" -delete; \
	rm -rf .pytest_cache htmlcov .coverage .mypy_cache .ruff_cache

module: ## Create new module scaffold (usage: make module NAME=dental)
	bash scripts/create_module.sh $(NAME)
