# Living with Fire Site Planner

Full-stack MVP planner that geocodes a street address, estimates the primary building footprint from Overture Maps, filters Living with Fire plants, and lays out an initial SVG-based site plan with draggable plant placements.

## Stack

- Backend: FastAPI, DuckDB, Overture runtime reads, OpenStreetMap geocoding
- Frontend: Vite, React, TypeScript, SVG workspace
- Deployment: Docker, Docker Compose

## Local development

### Single command

```bash
cd /Users/johnwilliams/Documents/Codex/lwf
make dev
```

That starts:

- API on `http://localhost:8000`
- Frontend on `http://localhost:5173`

The first run will create `.venv`, install Python packages, install frontend packages if needed, and bootstrap a workspace-local `uv`/`uvx` install into `.tools/bin`.

### Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd web
npm install
npm run dev
```

### Docker

```bash
docker compose up --build
```

This starts:

- API on `http://localhost:8000`
- Frontend on `http://localhost:8081`

The production-style frontend container serves the built Vite app with nginx and proxies `/api/*` to the FastAPI container.

If `docker` is not installed on your machine, use the non-Docker steps below instead.

## Current assumptions

- Overture is queried remotely at runtime
- Overture retrieval uses the verified CLI-style flow via `uvx overturemaps download --no-stac`
- Address geocoding uses an OpenStreetMap-based adapter
- Only the inferred primary structure drives the main diagram
- Plant placement is initialized from Living with Fire HIZ and minimum-distance data when available
- Dragged icon positions live in session state only

## Disclaimer

Footprint area is an estimate of the building footprint, not interior living square footage. Plant placement is an initial fire-smart recommendation and may need local expert review.

## Dependency checks

`GET /health` reports whether the configured Overture CLI executable is available to the backend process.
