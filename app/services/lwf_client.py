from __future__ import annotations

from typing import Any, Optional

import httpx

from app.core.config import Settings


class LwfClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def _get(self, path: str, params: Optional[dict[str, Any]] = None) -> Any:
        base = self.settings.lwf_base_url.rstrip("/")
        async with httpx.AsyncClient(timeout=self.settings.lwf_timeout_seconds) as client:
            response = await client.get(f"{base}{path}", params=params)
            response.raise_for_status()
            return response.json()

    async def get_openapi_spec(self) -> Any:
        return await self._get("/api/v2/docs-raw")

    async def get_field_guide(self) -> Any:
        return await self._get("/plant-fields.json")

    async def get_attribute_tree(self) -> Any:
        return await self._get("/api/v2/attributes/hierarchical")

    async def search_plants(self, search: Optional[str] = None, include_images: bool = True) -> Any:
        params: dict[str, Any] = {"includeImages": str(include_images).lower()}
        if search:
            params["search"] = search
        return await self._get("/api/v2/plants", params=params)

    async def get_plant_detail(self, plant_id: str) -> Any:
        return await self._get(f"/api/v2/plants/{plant_id}")

    async def get_plant_risk_reduction(self, plant_id: str) -> Any:
        return await self._get(f"/api/v2/plants/{plant_id}/risk-reduction")
