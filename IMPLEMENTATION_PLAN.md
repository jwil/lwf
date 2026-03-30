# LWF Landscaper Implementation Plan

## Goal

Reproduce the currently working `v0.1.35` build of the Living with Fire Landscaper application, including the Overture retrieval path that successfully returns a building footprint for known-good coordinates.

## Working Stack

- Frontend: `Vite + React + TypeScript`
- Backend: `FastAPI`
- Plant data source: `Living with Fire API`
- Geocoding: `Nominatim / OpenStreetMap` plus direct `lat,lon` input support
- Building footprint source: `Overture Maps`
- Local/dev process model:
  - backend on `127.0.0.1:8000`
  - frontend on `127.0.0.1:5173`
- Deployment shape:
  - self-hosted server
  - Python virtualenv for backend
  - Node/Vite build for frontend

## Key Architectural Decision

The working Overture path is not a pure in-process library call. The successful implementation uses a shell-backed retrieval pipeline:

1. Build a small bbox around the input point.
2. Invoke the repo-local wrapper script at [scripts/overture_download.sh](/Users/johnwilliams/Documents/Codex/lwf/scripts/overture_download.sh).
3. That script runs the repo-local `overturemaps` CLI under `/usr/bin/script` through `zsh`, which reproduces terminal behavior that works on this machine.
4. The CLI writes GeoJSON output to a temp file.
5. The backend reads that output file, strips terminal control noise, and reconstructs a valid `FeatureCollection` even when the file is truncated before the outer JSON closes.
6. The footprint matcher ranks returned polygons and selects the primary structure.

This shell-backed, partial-recovery architecture is the reason the current build works where earlier direct CLI and library approaches failed.

## Request Flow

1. User enters either:
   - a street address, or
   - a `lat,lon` pair
2. Backend resolves the point:
   - direct coordinate input bypasses geocoding
   - address input uses OSM geocoding
3. Backend constructs a bbox using the configured `overture_bbox_delta`
4. Backend requests Overture building data through the wrapper script
5. Backend parses either:
   - a complete `FeatureCollection`, or
   - a recovered partial `FeatureCollection` built from complete features already written to disk
6. Backend ranks candidates:
   - point containment first
   - nearest edge fallback second
7. Frontend renders:
   - property boundary polygon
   - plant placements
   - raw status JSON for debugging

## Core Files

- App entry: [app/main.py](/Users/johnwilliams/Documents/Codex/lwf/app/main.py)
- Overture retrieval: [app/services/overture_service.py](/Users/johnwilliams/Documents/Codex/lwf/app/services/overture_service.py)
- Footprint matching: [app/services/footprint_match_service.py](/Users/johnwilliams/Documents/Codex/lwf/app/services/footprint_match_service.py)
- Site plan orchestration: [app/services/site_plan_service.py](/Users/johnwilliams/Documents/Codex/lwf/app/services/site_plan_service.py)
- Overture wrapper: [scripts/overture_download.sh](/Users/johnwilliams/Documents/Codex/lwf/scripts/overture_download.sh)
- Frontend app shell: [web/src/app/App.tsx](/Users/johnwilliams/Documents/Codex/lwf/web/src/app/App.tsx)
- Frontend state/request flow: [web/src/hooks/useSitePlan.ts](/Users/johnwilliams/Documents/Codex/lwf/web/src/hooks/useSitePlan.ts)
- Frontend API client: [web/src/lib/api.ts](/Users/johnwilliams/Documents/Codex/lwf/web/src/lib/api.ts)

## Configuration That Matters

Working backend behavior currently depends on these settings in [app/core/config.py](/Users/johnwilliams/Documents/Codex/lwf/app/core/config.py):

- `overture_cli_executable`
- `overture_bbox_delta`
- `overture_cli_timeout_seconds`
- `plant_stage_timeout_seconds`

The wrapper script depends on:

- repo-local backend CLI path
- `/usr/bin/script`
- `zsh`

## Debug Requirements

The app should continue exposing raw debug data in the status panel, including:

- `raw_footprint`
- `overture_debug`
- `command_debug`
- `partial_output` when Overture output is incomplete
- `pipeline_debug`

This is required because Overture retrieval on this machine has been sensitive to execution environment and process mode.

## Local Startup

Backend:

```bash
cd /Users/johnwilliams/Documents/Codex/lwf
source .venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Frontend:

```bash
cd /Users/johnwilliams/Documents/Codex/lwf/web
npm run dev -- --host 127.0.0.1 --port 5173
```

Health check:

```bash
curl -s http://127.0.0.1:8000/health
```

Expected current result:

- `overture_cli_resolved` should point to [scripts/overture_download.sh](/Users/johnwilliams/Documents/Codex/lwf/scripts/overture_download.sh)

## Verification Standard

A build should not be considered valid unless all of the following pass:

1. `pytest`
2. frontend production build
3. `/health` returns the expected app
4. a live `POST /v1/site-plan/generate` call succeeds
5. the known coordinate `42.1967612978657,-122.7198114980994` returns `building_found: true`

## Known Good Coordinate

Use this coordinate for regression testing:

```text
42.1967612978657,-122.7198114980994
```

Expected behavior in the working build:

- `building_found: true`
- Overture feature id `093ab475-bce3-4acd-b122-631417932803`
- a polygon footprint is returned and rendered
