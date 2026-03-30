from __future__ import annotations

import time
from typing import Any, Optional

from app.core.config import Settings
from app.services.lwf_client import LwfClient


class AttributeCacheService:
    def __init__(self, settings: Settings, lwf_client: LwfClient) -> None:
        self.settings = settings
        self.lwf_client = lwf_client
        self._cached_field_guide: Optional[dict[str, Any]] = None
        self._cached_at: float = 0.0

    async def get_field_guide(self) -> dict[str, Any]:
        now = time.time()
        if self._cached_field_guide and now - self._cached_at < self.settings.lwf_cache_ttl_seconds:
            return self._cached_field_guide

        field_guide = await self.lwf_client.get_field_guide()
        self._cached_field_guide = field_guide
        self._cached_at = now
        return field_guide

    async def get_filter_metadata(self) -> list[dict[str, Any]]:
        field_guide = await self.get_field_guide()
        categories = field_guide.get("attributeCategories", [])
        wanted = {
            "Light Needs",
            "Water Amount",
            "Deer Resistance",
            "Flammability",
            "Home Ignition Zone (HIZ)",
        }

        results: list[dict[str, Any]] = []

        def visit(nodes: list[dict[str, Any]]) -> None:
            for node in nodes:
                if node.get("name") in wanted:
                    results.append(
                        {
                            "name": node.get("name"),
                            "id": node.get("id"),
                            "selectionType": node.get("selectionType"),
                            "valueType": node.get("valueType"),
                            "valuesAllowed": self._normalize_values_allowed(node.get("valuesAllowed") or []),
                        }
                    )
                visit(node.get("children", []))

        visit(categories)
        return results

    @staticmethod
    def _normalize_values_allowed(values: list[Any]) -> list[str]:
        normalized: list[str] = []
        for value in values:
            if isinstance(value, str):
                normalized.append(value)
                continue
            if isinstance(value, dict):
                for key in ("label", "name", "value", "displayValue"):
                    candidate = value.get(key)
                    if isinstance(candidate, str) and candidate:
                        normalized.append(candidate)
                        break
                else:
                    resolved = value.get("resolved")
                    if isinstance(resolved, dict):
                        candidate = resolved.get("value")
                        if isinstance(candidate, str) and candidate:
                            normalized.append(candidate)
            elif value is not None:
                normalized.append(str(value))
        return normalized
