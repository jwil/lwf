from __future__ import annotations

from app.core.config import Settings
from app.models.site_plan_models import DiagramViewBox, FootprintDiagram, SitePlanRequest, SitePlanResponse
from app.services.footprint_match_service import FootprintMatchService
from app.services.geocoding_service import GeocodingService
from app.services.lwf_client import LwfClient
from app.services.plant_filter_service import PlantFilterService
from app.services.placement_service import PlacementService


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
        geocode = await self.geocoding_service.geocode(request.address.full)
        footprint = self.footprint_service.get_footprint(geocode.lat, geocode.lon)

        search_results = await self.lwf_client.search_plants(include_images=request.filters.include_images)
        results = search_results.get("data", search_results)
        plants = results if isinstance(results, list) else results.get("plants", [])

        detailed_plants = []
        for plant in plants[: request.filters.max_results * 4]:
            plant_id = str(plant["id"])
            try:
                detailed = await self.lwf_client.get_plant_detail(plant_id)
            except Exception:
                continue
            detailed_plants.append(detailed.get("data", detailed))

        filtered = self.plant_filter_service.apply_filters(detailed_plants, request.filters)

        recommendations = []
        for plant in filtered:
            risk = None
            try:
                risk_data = await self.lwf_client.get_plant_risk_reduction(str(plant["id"]))
                if isinstance(risk_data, dict):
                    risk = risk_data.get("summary") or risk_data.get("text")
            except Exception:
                risk = None
            recommendations.append(self.plant_filter_service.to_recommendation(plant, risk))

        view_box = DiagramViewBox(
            width=self.settings.diagram_width,
            height=self.settings.diagram_height,
            padding=self.settings.diagram_padding,
        )
        canvas_geometry = (
            self.placement_service.geometry_to_canvas(footprint.geometry_geojson.model_dump())
            if footprint.geometry_geojson
            else None
        )
        placed = self.placement_service.place_plants(recommendations, view_box, canvas_geometry)

        return SitePlanResponse(
            address=request.address,
            geocode=geocode,
            footprint=FootprintDiagram(
                building_found=footprint.building_found,
                footprint_area_sqft=footprint.footprint_area_sqft,
                footprint_area_m2=footprint.footprint_area_m2,
                geometry_geojson=footprint.geometry_geojson,
                canvas_geometry=canvas_geometry,
            ),
            raw_footprint=footprint,
            diagram=view_box,
            plants=placed,
            disclaimers=[
                "Estimated building footprint area, not living square footage.",
                "Plant placement is an initial fire-smart recommendation and may need local expert review.",
            ],
        )
