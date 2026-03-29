.PHONY: backend frontend test build

backend:
	. .venv/bin/activate && uvicorn app.main:app --reload

frontend:
	cd web && npm run dev

test:
	. .venv/bin/activate && pytest

build:
	cd web && npm run build
