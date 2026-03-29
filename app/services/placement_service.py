from __future__ import annotations

from math import hypot
from typing import Optional

from app.core.config import Settings
from app.models.plant_models import PlantPlacement, PlantRecommendation
from app.models.site_plan_models import CanvasGeometry, DiagramViewBox


class PlacementService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def geometry_to_canvas(self, geometry: dict) -> CanvasGeometry:
        rings = geometry.get("coordinates", [[]])[0]
        if not rings:
            return CanvasGeometry(type="Polygon", paths=[])

        xs = [point[0] for point in rings]
        ys = [point[1] for point in rings]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        width = max(max_x - min_x, 1e-9)
        height = max(max_y - min_y, 1e-9)
        draw_width = self.settings.diagram_width - (self.settings.diagram_padding * 2)
        draw_height = self.settings.diagram_height - (self.settings.diagram_padding * 2)
        scale = min(draw_width / width, draw_height / height)

        path_parts = []
        for index, (x, y) in enumerate(rings):
            canvas_x = self.settings.diagram_padding + ((x - min_x) * scale)
            canvas_y = self.settings.diagram_padding + ((max_y - y) * scale)
            command = "M" if index == 0 else "L"
            path_parts.append(f"{command}{canvas_x:.2f},{canvas_y:.2f}")
        path_parts.append("Z")
        return CanvasGeometry(type="Polygon", paths=[" ".join(path_parts)])

    def place_plants(
        self,
        plants: list[PlantRecommendation],
        view_box: DiagramViewBox,
        canvas_geometry: Optional[CanvasGeometry] = None,
    ) -> list[PlantRecommendation]:
        placed: list[PlantRecommendation] = []
        center_x = view_box.width / 2
        center_y = view_box.height / 2
        ring = self._ring_points(view_box, canvas_geometry)

        for index, plant in enumerate(plants):
            point = ring[index % len(ring)] if ring else (center_x, center_y)
            x, y = point
            setback = self._setback_from_attributes(plant)
            hiz = self._hiz_from_attributes(plant)
            plant.placement = PlantPlacement(
                icon="plant-icons/shrub.svg",
                x=round(x, 2),
                y=round(y, 2),
                autoPlaced=True,
                setback_feet=setback,
                hiz_zone=hiz,
            )
            placed.append(plant)
        return placed

    def _setback_from_attributes(self, plant: PlantRecommendation) -> float:
        for attribute in plant.attributes:
            if attribute.name == "Idaho Database--minimum planting distance in feet on flat terrain":
                try:
                    return float(attribute.display_value or attribute.raw_value or self.settings.default_placement_distance_ft)
                except (TypeError, ValueError):
                    break
        return self.settings.default_placement_distance_ft

    @staticmethod
    def _hiz_from_attributes(plant: PlantRecommendation) -> Optional[str]:
        for attribute in plant.attributes:
            if attribute.name == "Home Ignition Zone (HIZ)":
                return attribute.display_value or attribute.raw_value
        return None

    def _ring_points(
        self,
        view_box: DiagramViewBox,
        canvas_geometry: Optional[CanvasGeometry],
    ) -> list[tuple[float, float]]:
        if not canvas_geometry or not canvas_geometry.paths:
            return [
                (view_box.width * 0.5, view_box.height * 0.18),
                (view_box.width * 0.78, view_box.height * 0.3),
                (view_box.width * 0.82, view_box.height * 0.55),
                (view_box.width * 0.68, view_box.height * 0.78),
                (view_box.width * 0.35, view_box.height * 0.82),
                (view_box.width * 0.18, view_box.height * 0.55),
                (view_box.width * 0.22, view_box.height * 0.28),
            ]

        points = self._extract_points(canvas_geometry.paths[0])
        if not points:
            return []

        min_x = min(point[0] for point in points)
        max_x = max(point[0] for point in points)
        min_y = min(point[1] for point in points)
        max_y = max(point[1] for point in points)
        expansion = 90.0
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2

        ring = [
            (min_x - expansion, min_y - expansion),
            (center_x, min_y - expansion),
            (max_x + expansion, min_y - expansion),
            (max_x + expansion, center_y),
            (max_x + expansion, max_y + expansion),
            (center_x, max_y + expansion),
            (min_x - expansion, max_y + expansion),
            (min_x - expansion, center_y),
        ]
        return [
            (
                min(max(x, view_box.padding), view_box.width - view_box.padding),
                min(max(y, view_box.padding), view_box.height - view_box.padding),
            )
            for x, y in ring
        ]

    @staticmethod
    def _extract_points(path: str) -> list[tuple[float, float]]:
        points: list[tuple[float, float]] = []
        for token in path.split():
            if token == "Z":
                continue
            token = token[1:]
            if "," not in token:
                continue
            x_str, y_str = token.split(",", 1)
            try:
                point = (float(x_str), float(y_str))
            except ValueError:
                continue
            if not points or hypot(point[0] - points[-1][0], point[1] - points[-1][1]) > 0:
                points.append(point)
        return points
