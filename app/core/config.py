from functools import lru_cache
from typing import Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="LWF_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Living with Fire Site Planner"
    environment: Literal["development", "test", "production"] = "development"
    api_v1_prefix: str = "/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    geocoder_user_agent: str = "lwf-site-planner/0.1"
    geocoder_base_url: str = "https://nominatim.openstreetmap.org"
    geocoder_timeout_seconds: float = 10.0

    overture_release: str = "2026-02-18.0"
    overture_s3_region: str = "us-west-2"
    overture_bbox_delta: float = 0.0003
    overture_cli_executable: str = "/Users/johnwilliams/Documents/Codex/lwf/scripts/overture_download.sh"
    overture_cli_refresh: bool = False
    overture_cli_timeout_seconds: float = 15.0

    lwf_base_url: str = "https://lwf-api.vercel.app"
    lwf_timeout_seconds: float = 15.0
    lwf_cache_ttl_seconds: int = 3600
    site_plan_timeout_seconds: float = 60.0
    plant_detail_fetch_limit: int = 16
    plant_stage_timeout_seconds: float = 10.0

    diagram_width: int = 900
    diagram_height: int = 700
    diagram_padding: int = 60
    default_placement_distance_ft: float = 5.0
    min_icon_spacing_ft: float = 3.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
