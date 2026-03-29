from __future__ import annotations

from typing import Any, Optional

from app.models.plant_models import PlantAttribute, PlantFilterSet, PlantRecommendation


class PlantFilterService:
    HIZ_ATTRIBUTE_NAME = "Home Ignition Zone (HIZ)"
    MIN_DISTANCE_ATTRIBUTE_NAME = "Idaho Database--minimum planting distance in feet on flat terrain"
    FLAMMABILITY_NAMES = {"Flammability", "Flammability Rating"}

    def apply_filters(
        self,
        plants: list[dict[str, Any]],
        filters: PlantFilterSet,
    ) -> list[dict[str, Any]]:
        def matches_values(plant: dict[str, Any], target: str, allowed: list[str]) -> bool:
            if not allowed:
                return True
            values = self._resolved_values(plant, target)
            return any(value in allowed for value in values)

        def matches_deer(plant: dict[str, Any]) -> bool:
            if filters.deer_resistance is None:
                return True
            values = self._resolved_values(plant, "Deer Resistance")
            return bool(values) if filters.deer_resistance else True

        filtered = []
        for plant in plants:
            if not matches_values(plant, "Light Needs", filters.light):
                continue
            if not matches_values(plant, "Water Amount", filters.water):
                continue
            if filters.flammability and not self._matches_any_attribute(
                plant,
                self.FLAMMABILITY_NAMES,
                filters.flammability,
            ):
                continue
            if not matches_deer(plant):
                continue
            filtered.append(plant)
            if len(filtered) >= filters.max_results:
                break
        return filtered

    def to_recommendation(self, plant: dict[str, Any], risk_text: Optional[str] = None) -> PlantRecommendation:
        common_name = plant.get("commonName") or plant.get("common_name") or "Unknown Plant"
        scientific_name = " ".join(
            part for part in [plant.get("genus"), plant.get("species")] if part
        ) or None
        attributes = [
            PlantAttribute(
                name=value.get("attributeName", ""),
                raw_value=value.get("rawValue"),
                display_value=(value.get("resolved") or {}).get("value"),
            )
            for value in plant.get("values", [])
            if value.get("attributeName") in {
                "Light Needs",
                "Water Amount",
                "Deer Resistance",
                "Flammability",
                self.HIZ_ATTRIBUTE_NAME,
                self.MIN_DISTANCE_ATTRIBUTE_NAME,
            }
        ]
        primary_image = plant.get("primaryImage") or {}
        return PlantRecommendation(
            id=str(plant["id"]),
            common_name=common_name,
            scientific_name=scientific_name,
            image_url=primary_image.get("url"),
            attributes=attributes,
            risk_reduction=risk_text,
        )

    @staticmethod
    def _resolved_values(plant: dict[str, Any], attribute_name: str) -> list[str]:
        matches = []
        for value in plant.get("values", []):
            if value.get("attributeName") != attribute_name:
                continue
            resolved = value.get("resolved") or {}
            if isinstance(resolved.get("value"), list):
                matches.extend(str(item) for item in resolved["value"])
            elif resolved.get("value") is not None:
                matches.append(str(resolved["value"]))
        return matches

    def _matches_any_attribute(
        self,
        plant: dict[str, Any],
        attribute_names: set[str],
        allowed: list[str],
    ) -> bool:
        if not allowed:
            return True
        values: list[str] = []
        for attribute_name in attribute_names:
            values.extend(self._resolved_values(plant, attribute_name))
        return any(value in allowed for value in values)
