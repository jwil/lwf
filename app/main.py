from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.footprints import router as footprint_router
from app.api.routes.plants import router as plants_router
from app.api.routes.site_plans import router as site_plan_router
from app.dependencies import get_overture_service
from app.core.config import get_settings
from app.core.logging import configure_logging

configure_logging()

app = FastAPI(title="Living with Fire Site Planner")


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def check_external_dependencies() -> None:
    overture_service = get_overture_service()
    available, resolved = overture_service.cli_available()
    if available:
        app.state.overture_cli_status = {"available": True, "resolved": resolved}
    else:
        app.state.overture_cli_status = {"available": False, "resolved": resolved}


@app.get("/health")
def health() -> dict[str, str]:
    cli_status = getattr(app.state, "overture_cli_status", {"available": False, "resolved": "unknown"})
    return {
        "status": "ok",
        "overture_cli_available": "true" if cli_status["available"] else "false",
        "overture_cli_resolved": str(cli_status["resolved"]),
    }


app.include_router(footprint_router)
app.include_router(plants_router)
app.include_router(site_plan_router)
