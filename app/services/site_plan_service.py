from __future__ import annotations

import asyncio
import logging
import re
import time
import traceback
from typing import Optional

from app.core.config import Settings
from app.models.address_models import GeocodeResult
from app.models.footprint_models import CoordinateInput, FootprintResult
from app.models.site_plan_models import DiagramViewBox, FootprintDiagram, SitePlanRequest, SitePlanResponse
from app.services.footprint_match_service import FootprintMatchService
from app.services.geocoding_service import GeocodingService
from app.services.lwf_client import LwfClient
from app.services.plant_filter_service import PlantFilterService
from app.services.placement_service import PlacementService

logger = logging.getLogger(__name__)
LAT_LON_PATTERN = re.compile(
    r"^\s*(-?\d{1,3}(?:\.\d+)?)\s*,\s*(-?\d{1,3}(?:\.\d+)?)\s*$"
)


class SitePlanService:
    def __init__(
        self,
        settings: Settings,
        geocoding_service: GeocodingService,
        footprint_service: FootprintMatchService,
        lwf_client: LwfClient,
        plant_filter_service: PlantFilterService,
        placement_service: PlacementService,
    ) -> None:
        self.settings = settings
        self.geocoding_service = geocoding_service
        self.footprint_service = footprint_service
        self.lwf_client = lwf_client
        self.plant_filter_service = plant_filter_service
        self.placement_service = placement_service

    async def generate(self, request: SitePlanRequest) -> SitePlanResponse:
        pipeline_debug: dict = {"steps": []}
        started_at = time.monotonic()

        def record_step(step: str, status: str, **extra: object) -> None:
            pipeline_debug["steps"].append(
                {
                    "step": step,
                    "status": status,
                    "elapsed_ms": round((time.monotonic() - started_at) * 1000, 1),
                    **extra,
                }
            )

        record_step("input", "start", input=request.address.full)
        geocode = await self._resolve_input(request.address.full)
        record_step("geocode", "complete", provider=geocode.provider, lat=geocode.lat, lon=geocode.lon)
        footprint = await self._safe_footprint_lookup(geocode.lat, geocode.lon)
        record_step(
            "footprint",
            "complete",
            building_found=footprint.building_found,
            match_method=footprint.match_method,
        )

        view_box = DiagramViewBox(
            width=self.settings.diagram_width,
            height=self.settings.diagram_height,
            padding=self.settings.diagram_padding,
        )
        geometry_models = [
            geometry.model_dump()
            for geometry in [footprint.geometry_geojson, *footprint.secondary_geometry_geojson]
            if geometry is not None
        ]
        canvas_geometries, feet_to_pixels = self.placement_service.geometries_to_canvas(geometry_models)
        canvas_geometry = canvas_geometries[0] if canvas_geometries else None
        secondary_canvas_geometry = canvas_geometries[1:] if len(canvas_geometries) > 1 else []

        raw_plants: dict = {}

        if request.include_plants:
            plants, raw_plants = await self._safe_plant_details(request, record_step)
            record_step("plant_details", "complete", detailed_plant_count=len(plants))

            filtered = self.plant_filter_service.apply_filters(plants, request.filters)
            record_step("plant_filter", "complete", filtered_count=len(filtered))

            recommendations = await self._build_recommendations(filtered, record_step)
            record_step("risk_reduction", "complete", recommendation_count=len(recommendations))
        else:
            plants = []
            recommendations = []
            raw_plants = {"mode": "property_only_request"}
            record_step("plant_search", "skipped", reason="property_only_request")
            record_step("plant_details", "skipped", reason="property_only_request", detailed_plant_count=0)
            record_step("plant_filter", "skipped", reason="property_only_request", filtered_count=0)
            record_step("risk_reduction_batch", "skipped", reason="property_only_request")
            record_step("risk_reduction", "skipped", reason="property_only_request", recommendation_count=0)

        placed = self.placement_service.place_plants(recommendations, view_box, canvas_geometry)
        record_step("placement", "complete", placed_count=len(placed))
        pipeline_debug["total_elapsed_ms"] = round((time.monotonic() - started_at) * 1000, 1)

        return SitePlanResponse(
            address=request.address,
            geocode=geocode,
            footprint=FootprintDiagram(
                building_found=footprint.building_found,
                footprint_area_sqft=footprint.footprint_area_sqft,
                footprint_area_m2=footprint.footprint_area_m2,
                geometry_geojson=footprint.geometry_geojson,
                canvas_geometry=canvas_geometry,
                secondary_geometry_geojson=footprint.secondary_geometry_geojson,
                secondary_canvas_geometry=secondary_canvas_geometry,
                feet_to_pixels=feet_to_pixels if feet_to_pixels > 0 else None,
            ),
            raw_footprint=footprint,
            diagram=view_box,
            plants=placed,
            raw_plants=raw_plants,
            pipeline_debug=pipeline_debug,
            disclaimers=[
                "Estimated building footprint area, not living square footage.",
                *(
                    ["Plant placement is an initial fire-smart recommendation and may need local expert review."]
                    if request.include_plants
                    else []
                ),
            ],
        )

    async def _resolve_input(self, raw_input: str) -> GeocodeResult:
        coordinate_match = LAT_LON_PATTERN.match(raw_input)
        if coordinate_match:
            lat = float(coordinate_match.group(1))
            lon = float(coordinate_match.group(2))
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return GeocodeResult(
                    query=raw_input,
                    normalized_address=f"{lat:.7f}, {lon:.7f}",
                    lat=lat,
                    lon=lon,
                    provider="Direct coordinate input",
                    confidence=1.0,
                )
        return await self.geocoding_service.geocode(raw_input)

    async def _safe_footprint_lookup(self, lat: float, lon: float) -> FootprintResult:
        try:
            return await asyncio.to_thread(self.footprint_service.get_footprint, lat, lon, True)
        except Exception as exc:
            logger.warning("Footprint lookup failed: %s", exc)
            return FootprintResult(
                input=CoordinateInput(lat=lat, lon=lon),
                building_found=False,
                match_method="lookup_failed",
                confidence="low",
                overture_debug={
                    "wrapper_exception": {
                        "type": type(exc).__name__,
                        "message": str(exc),
                        "traceback": traceback.format_exc(),
                    }
                },
            )

    async def _safe_plant_details(self, request: SitePlanRequest, record_step) -> tuple[list[dict], dict]:
        raw_plants: dict = {}
        try:
            search_results = await asyncio.wait_for(
                self.lwf_client.search_plants(include_images=request.filters.include_images),
                timeout=self.settings.plant_stage_timeout_seconds,
            )
        except Exception as exc:
            logger.warning("Plant search failed: %s", exc)
            record_step("plant_search", "error", error=str(exc))
            return [], {"search_error": str(exc)}

        raw_plants["search_response"] = search_results
        results = search_results.get("data", search_results)
        plants = results if isinstance(results, list) else results.get("plants", [])
        record_step("plant_search", "complete", search_result_count=len(plants))
        limit = min(
            max(request.filters.max_results * 2, request.filters.max_results),
            self.settings.plant_detail_fetch_limit,
        )
        detail_tasks = [
            self._fetch_plant_detail(str(plant["id"]))
            for plant in plants[:limit]
            if plant.get("id") is not None
        ]
        try:
            details = await asyncio.wait_for(
                asyncio.gather(*detail_tasks, return_exceptions=True),
                timeout=self.settings.plant_stage_timeout_seconds,
            )
        except Exception as exc:
            logger.warning("Plant detail stage failed: %s", exc)
            record_step("plant_detail_batch", "error", error=str(exc), requested_count=len(detail_tasks))
            return [], {"search_response": search_results, "detail_error": str(exc)}
        record_step("plant_detail_batch", "complete", requested_count=len(detail_tasks))
        successful_details = [detail for detail in details if isinstance(detail, dict)]
        raw_plants["detail_responses"] = successful_details
        raw_plants["detail_failures"] = [str(detail) for detail in details if not isinstance(detail, dict)]
        return successful_details, raw_plants

    async def _fetch_plant_detail(self, plant_id: str) -> Optional[dict]:
        try:
            detail = await asyncio.wait_for(
                self.lwf_client.get_plant_detail(plant_id),
                timeout=self.settings.lwf_timeout_seconds,
            )
        except Exception as exc:
            logger.warning("Plant detail fetch failed for %s: %s", plant_id, exc)
            return None
        data = detail.get("data", detail)
        return data if isinstance(data, dict) else None

    async def _build_recommendations(self, plants: list[dict], record_step) -> list:
        recommendations = []
        record_step("risk_reduction_batch", "skipped", reason="endpoint_unreliable")
        for plant in plants:
            recommendations.append(self.plant_filter_service.to_recommendation(plant, None))
        return recommendations

    async def _fetch_risk_reduction(self, plant_id: str) -> Optional[str]:
        try:
            risk_data = await asyncio.wait_for(
                self.lwf_client.get_plant_risk_reduction(plant_id),
                timeout=self.settings.lwf_timeout_seconds,
            )
        except Exception as exc:
            logger.warning("Risk reduction fetch failed for %s: %s", plant_id, exc)
            return None
        if isinstance(risk_data, dict):
            return risk_data.get("summary") or risk_data.get("text")
        return None
