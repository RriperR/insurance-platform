PYTHON ?= uv run
MANAGE := $(PYTHON) python manage.py

.PHONY: install sync dev migrate makemigrations shell test lint format typecheck check docker-up docker-down

install:
	uv sync --dev

sync:
	uv sync --dev

dev:
	$(MANAGE) runserver 0.0.0.0:8000

migrate:
	$(MANAGE) migrate

makemigrations:
	$(MANAGE) makemigrations

shell:
	$(MANAGE) shell

test:
	uv run pytest

lint:
	uv run ruff check .

format:
	uv run ruff format .

typecheck:
	uv run mypy .

check:
	uv run ruff check .
	uv run mypy .
	uv run pytest

docker-up:
	docker compose up --build

docker-down:
	docker compose down --remove-orphans
