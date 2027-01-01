.PHONY: backend-install frontend-install test lint format

backend-install:
	python -m pip install -r backend/requirements-dev.txt

frontend-install:
	cd frontend && npm ci

test:
	pytest -q

lint:
	ruff check backend tests
	ruff format --check backend tests
	cd frontend && npm run lint && npm run typecheck

format:
	ruff format backend tests
