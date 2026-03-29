from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class PlantFilterSet(BaseModel):
    light: list[str] = Field(default_factory=list)
    water: list[str] = Field(default_factory=list)
    flammability: list[str] = Field(default_factory=list)
    deer_resistance: Optional[bool] = None
    include_images: bool = True
    max_results: int = Field(default=12, ge=1, le=24)


class PlantAttribute(BaseModel):
    name: str
    raw_value: Optional[str] = None
    display_value: Optional[str] = None


class PlantPlacement(BaseModel):
    icon: str
    x: float
    y: float
    autoPlaced: bool = True
    setback_feet: Optional[float] = None
    hiz_zone: Optional[str] = None


class PlantRecommendation(BaseModel):
    id: str
    common_name: str
    scientific_name: Optional[str] = None
    image_url: Optional[str] = None
    attributes: list[PlantAttribute] = Field(default_factory=list)
    risk_reduction: Optional[str] = None
    placement: Optional[PlantPlacement] = None
