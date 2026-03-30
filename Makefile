.PHONY: backend frontend test build dev

backend:
	. .venv/bin/activate && uvicorn app.main:app --reload

frontend:
	cd web && npm run dev

dev:
	bash scripts/start_local.sh

test:
	. .venv/bin/activate && pytest

build:
	cd web && npm run build
