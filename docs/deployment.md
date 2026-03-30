# Deployment

Recommended self-hosted deployment target:

- Linux VPS
- Docker Engine
- Docker Compose
- Optional outer reverse proxy such as Caddy or nginx for TLS and domain routing

## Compose deployment

```bash
docker compose up --build -d
```

Services:

- `api`: FastAPI on port `8000`
- `web`: nginx serving the built frontend on port `8081`

The frontend proxies `/api/*` to the backend container, so the browser only needs the frontend origin.

The backend image includes `uv` and `uvx` so Overture CLI lookups are available at runtime without per-request installation.

## Recommended server layout

1. Put this repo on the server.
2. Set environment variables in a `.env` file if needed.
3. Run `docker compose up --build -d`.
4. Put Caddy or nginx in front of port `8081` for TLS termination.

## Notes

- The app currently relies on runtime access to Overture and OpenStreetMap/Living with Fire endpoints.
- No persistent database is required in v1.
- Session changes to plant icon positions are client-side only in this phase.
