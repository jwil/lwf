from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.footprints import router as footprint_router
from app.api.routes.plants import router as plants_router
from app.api.routes.site_plans import router as site_plan_router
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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(footprint_router)
app.include_router(plants_router)
app.include_router(site_plan_router)
