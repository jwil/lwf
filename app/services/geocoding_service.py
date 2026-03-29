from __future__ import annotations

from urllib.parse import quote

import httpx

from app.core.config import Settings
from app.models.address_models import GeocodeResult


class GeocodingService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def geocode(self, address: str) -> GeocodeResult:
        params = {
            "q": address,
            "format": "jsonv2",
            "limit": 1,
        }
        headers = {"User-Agent": self.settings.geocoder_user_agent}
        url = f"{self.settings.geocoder_base_url}/search"

        async with httpx.AsyncClient(timeout=self.settings.geocoder_timeout_seconds) as client:
            response = await client.get(url, params=params, headers=headers)
            response.raise_for_status()
            results = response.json()

        if not results:
            raise ValueError(f"No geocoding result for address: {quote(address)}")

        top = results[0]
        return GeocodeResult(
            query=address,
            normalized_address=top.get("display_name", address),
            lat=float(top["lat"]),
            lon=float(top["lon"]),
            provider="OpenStreetMap Nominatim",
            confidence=top.get("importance"),
        )
