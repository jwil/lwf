from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class CoordinateInput(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


class FootprintQuery(CoordinateInput):
    include_secondary: bool = False


class GeoJsonGeometry(BaseModel):
    type: str
    coordinates: list


class CandidateBuilding(BaseModel):
    id: str
    source: str = "Overture Maps Buildings"
    geometry_geojson: GeoJsonGeometry
    properties: dict = Field(default_factory=dict)
    distance_meters: Optional[float] = None
    edge_distance_meters: Optional[float] = None
    area_m2: Optional[float] = None
    query_delta: Optional[float] = None
    score: Optional[float] = None
    contains_point: bool = False
    is_primary: bool = False


class FootprintResult(BaseModel):
    input: CoordinateInput
    building_found: bool
    match_method: str
    properties: dict = Field(default_factory=dict)
    footprint_area_m2: Optional[float] = None
    footprint_area_sqft: Optional[float] = None
    geometry_geojson: Optional[GeoJsonGeometry] = None
    secondary_geometry_geojson: list[GeoJsonGeometry] = Field(default_factory=list)
    candidate_debug: list[CandidateBuilding] = Field(default_factory=list)
    query_delta_used: Optional[float] = None
    overture_debug: dict = Field(default_factory=dict)
    source: str = "Overture Maps Buildings"
    confidence: str = "low"
    disclaimer: str = (
        "Estimated building footprint area; not assessor-grade living square footage."
    )
