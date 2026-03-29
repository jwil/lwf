from __future__ import annotations

from app.models.footprint_models import CandidateBuilding, CoordinateInput, FootprintResult, GeoJsonGeometry
from app.services.area_service import AreaService
from app.services.overture_service import OvertureService


class FootprintMatchService:
    def __init__(self, overture_service: OvertureService, area_service: AreaService) -> None:
        self.overture_service = overture_service
        self.area_service = area_service

    def get_footprint(self, lat: float, lon: float, include_secondary: bool = False) -> FootprintResult:
        candidates = self.overture_service.query_candidates(lat=lat, lon=lon)
        if not candidates:
            return FootprintResult(
                input=CoordinateInput(lat=lat, lon=lon),
                building_found=False,
                match_method="no_match",
            )

        primary = candidates[0]
        area_m2 = self.area_service.compute_area_m2(primary["geometry_geojson"])
        secondaries = [GeoJsonGeometry(**item["geometry_geojson"]) for item in candidates[1:4]] if include_secondary else []

        return FootprintResult(
            input=CoordinateInput(lat=lat, lon=lon),
            building_found=True,
            match_method="contains_then_distance",
            footprint_area_m2=area_m2,
            footprint_area_sqft=self.area_service.square_feet_from_m2(area_m2),
            geometry_geojson=GeoJsonGeometry(**primary["geometry_geojson"]),
            secondary_geometry_geojson=secondaries,
            confidence="medium" if primary["contains_point"] else "low",
        )
