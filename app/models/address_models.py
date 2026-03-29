from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class AddressInput(BaseModel):
    full: str = Field(min_length=5, description="Single-line full postal address")


class GeocodeResult(BaseModel):
    query: str
    normalized_address: str
    lat: float
    lon: float
    provider: str
    confidence: Optional[float] = None
