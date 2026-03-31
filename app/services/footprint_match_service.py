from __future__ import annotations

import traceback

from app.models.footprint_models import CandidateBuilding, CoordinateInput, FootprintResult, GeoJsonGeometry
from app.services.area_service import AreaService
from app.services.overture_service import OvertureService


class FootprintMatchService:
    def __init__(self, overture_service: OvertureService, area_service: AreaService) -> None:
        self.overture_service = overture_service
        self.area_service = area_service

    def get_footprint(self, lat: float, lon: float, include_secondary: bool = False) -> FootprintResult:
        all_candidates: list[dict] = []
        ranked: list[dict] = []
        query_delta_used = None
        overture_debug: dict = {}

        try:
            for delta in self._search_deltas():
                debug_payload = self.overture_service.fetch_geojson_debug(lat=lat, lon=lon, delta=delta)
                overture_debug[str(delta)] = debug_payload
                candidates = self.overture_service._candidates_from_payload(
                    payload=debug_payload.get("raw_payload", {}),
                    lat=lat,
                    lon=lon,
                    delta=delta,
                )
                all_candidates.extend(candidates[:10])
                ranked = self._rank_candidates(candidates)
                if ranked:
                    query_delta_used = delta
                    break

            if not ranked:
                return FootprintResult(
                    input=CoordinateInput(lat=lat, lon=lon),
                    building_found=False,
                    match_method="no_match",
                    candidate_debug=self._debug_candidates(all_candidates),
                    overture_debug=overture_debug,
                )

            primary = ranked[0]
            area_m2 = self.area_service.compute_area_m2(primary["geometry_geojson"])
            secondaries = (
                [GeoJsonGeometry(**item["geometry_geojson"]) for item in ranked[1:9]]
                if include_secondary
                else []
            )

            return FootprintResult(
                input=CoordinateInput(lat=lat, lon=lon),
                building_found=True,
                match_method="point_inside_polygon_or_nearest_polygon",
                properties=primary.get("properties", {}),
                footprint_area_m2=area_m2,
                footprint_area_sqft=self.area_service.square_feet_from_m2(area_m2),
                geometry_geojson=GeoJsonGeometry(**primary["geometry_geojson"]),
                secondary_geometry_geojson=secondaries,
                candidate_debug=self._debug_candidates(ranked),
                query_delta_used=query_delta_used,
                overture_debug=overture_debug,
                confidence=self._confidence_for(primary),
            )
        except Exception as exc:
            overture_debug["exception"] = {
                "type": type(exc).__name__,
                "message": str(exc),
                "traceback": traceback.format_exc(),
            }
            return FootprintResult(
                input=CoordinateInput(lat=lat, lon=lon),
                building_found=False,
                match_method="lookup_failed",
                candidate_debug=self._safe_debug_candidates(all_candidates),
                query_delta_used=query_delta_used,
                overture_debug=overture_debug,
                confidence="low",
            )

    def _search_deltas(self) -> list[float]:
        base = self.overture_service.settings.overture_bbox_delta
        return [base]

    def _rank_candidates(self, candidates: list[dict]) -> list[dict]:
        containing = [candidate for candidate in candidates if candidate.get("contains_point")]
        if containing:
            containing.sort(key=lambda item: item.get("area_m2") or float("inf"))
            for index, candidate in enumerate(containing):
                candidate["score"] = round(1000.0 - (candidate.get("area_m2") or 0.0), 2)
                candidate["is_primary"] = index == 0
            return containing

        fallback = list(candidates)
        fallback.sort(key=lambda item: item.get("edge_distance_meters") or float("inf"))
        for index, candidate in enumerate(fallback):
            edge_distance = candidate.get("edge_distance_meters") or 0.0
            candidate["score"] = round(max(0.0, 100.0 - edge_distance), 2)
            candidate["is_primary"] = index == 0
        return fallback

    @staticmethod
    def _debug_candidates(candidates: list[dict]) -> list[CandidateBuilding]:
        return [
            CandidateBuilding(
                id=item["id"],
                geometry_geojson=GeoJsonGeometry(**item["geometry_geojson"]),
                properties=item.get("properties", {}),
                distance_meters=item.get("distance_meters"),
                edge_distance_meters=item.get("edge_distance_meters"),
                area_m2=item.get("area_m2"),
                query_delta=item.get("query_delta"),
                score=item.get("score"),
                contains_point=item.get("contains_point", False),
                is_primary=item.get("is_primary", index == 0),
            )
            for index, item in enumerate(candidates[:5])
        ]

    def _safe_debug_candidates(self, candidates: list[dict]) -> list[CandidateBuilding]:
        try:
            return self._debug_candidates(candidates)
        except Exception:
            return []

    @staticmethod
    def _confidence_for(candidate: dict) -> str:
        if candidate.get("contains_point"):
            return "high"
        edge_distance = candidate.get("edge_distance_meters")
        if edge_distance is not None and edge_distance <= 20:
            return "medium"
        return "low"
