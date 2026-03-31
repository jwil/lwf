import asyncio

from app.core.config import Settings
from app.models.address_models import AddressInput
from app.models.footprint_models import CoordinateInput, FootprintResult, GeoJsonGeometry
from app.models.plant_models import PlantFilterSet
from app.models.site_plan_models import SitePlanRequest
from app.services.placement_service import PlacementService
from app.services.plant_filter_service import PlantFilterService
from app.services.site_plan_service import SitePlanService


class StubGeocodingService:
    async def geocode(self, raw_input: str):
        raise AssertionError("Geocoder should not be used for direct coordinate input")


class StubFootprintService:
    def get_footprint(self, lat: float, lon: float, include_secondary: bool = False):
        assert include_secondary is True
        geometry = GeoJsonGeometry(
            type="Polygon",
            coordinates=[[[-122.0, 42.0], [-122.0, 42.001], [-121.999, 42.001], [-121.999, 42.0], [-122.0, 42.0]]],
        )
        secondary = GeoJsonGeometry(
            type="Polygon",
            coordinates=[[[-121.998, 42.0], [-121.998, 42.001], [-121.997, 42.001], [-121.997, 42.0], [-121.998, 42.0]]],
        )
        return FootprintResult(
            input=CoordinateInput(lat=lat, lon=lon),
            building_found=True,
            match_method="point_inside_polygon_or_nearest_polygon",
            footprint_area_m2=100.0,
            footprint_area_sqft=1076.39,
            geometry_geojson=geometry,
            secondary_geometry_geojson=[secondary],
        )


class StubLwfClient:
    async def search_plants(self, search=None, include_images=True):
        raise AssertionError("Plant search should be skipped")


def test_property_only_request_skips_plant_fetch_and_returns_secondary_canvas_geometry():
    service = SitePlanService(
        settings=Settings(),
        geocoding_service=StubGeocodingService(),
        footprint_service=StubFootprintService(),
        lwf_client=StubLwfClient(),
        plant_filter_service=PlantFilterService(),
        placement_service=PlacementService(Settings()),
    )

    response = asyncio.run(
        service.generate(
            SitePlanRequest(
                address=AddressInput(full="42.1967612978657,-122.7198114980994"),
                filters=PlantFilterSet(),
                include_plants=False,
            )
        )
    )

    assert response.plants == []
    assert response.footprint.building_found is True
    assert len(response.footprint.secondary_canvas_geometry) == 1
    assert response.footprint.feet_to_pixels is not None
    assert response.raw_plants == {"mode": "property_only_request"}
    assert response.pipeline_debug["steps"][2]["step"] == "footprint"
    assert any(step["step"] == "plant_search" and step["status"] == "skipped" for step in response.pipeline_debug["steps"])
