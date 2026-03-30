from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from app.models.address_models import AddressInput, GeocodeResult
from app.models.footprint_models import FootprintResult, GeoJsonGeometry
from app.models.plant_models import PlantFilterSet, PlantRecommendation


class SitePlanRequest(BaseModel):
    address: AddressInput
    filters: PlantFilterSet = Field(default_factory=PlantFilterSet)


class DiagramViewBox(BaseModel):
    width: int
    height: int
    padding: int


class CanvasGeometry(BaseModel):
    type: str
    paths: list[str]


class FootprintDiagram(BaseModel):
    building_found: bool
    footprint_area_sqft: Optional[float] = None
    footprint_area_m2: Optional[float] = None
    geometry_geojson: Optional[GeoJsonGeometry] = None
    canvas_geometry: Optional[CanvasGeometry] = None


class SitePlanResponse(BaseModel):
    address: AddressInput
    geocode: GeocodeResult
    footprint: FootprintDiagram
    raw_footprint: FootprintResult
    diagram: DiagramViewBox
    plants: list[PlantRecommendation]
    pipeline_debug: dict = Field(default_factory=dict)
    disclaimers: list[str]
