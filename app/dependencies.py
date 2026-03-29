from app.core.config import Settings, get_settings
from app.services.area_service import AreaService
from app.services.attribute_cache_service import AttributeCacheService
from app.services.footprint_match_service import FootprintMatchService
from app.services.geocoding_service import GeocodingService
from app.services.lwf_client import LwfClient
from app.services.overture_service import OvertureService
from app.services.plant_filter_service import PlantFilterService
from app.services.placement_service import PlacementService
from app.services.site_plan_service import SitePlanService


def get_geocoding_service() -> GeocodingService:
    return GeocodingService(get_settings())


def get_overture_service() -> OvertureService:
    return OvertureService(get_settings())


def get_lwf_client() -> LwfClient:
    return LwfClient(get_settings())


def get_attribute_cache_service() -> AttributeCacheService:
    return AttributeCacheService(get_settings(), get_lwf_client())


def get_area_service() -> AreaService:
    return AreaService()


def get_plant_filter_service() -> PlantFilterService:
    return PlantFilterService()


def get_placement_service() -> PlacementService:
    return PlacementService(get_settings())


def get_footprint_service() -> FootprintMatchService:
    return FootprintMatchService(
        overture_service=get_overture_service(),
        area_service=get_area_service(),
    )


def get_site_plan_service() -> SitePlanService:
    settings: Settings = get_settings()
    return SitePlanService(
        settings=settings,
        geocoding_service=get_geocoding_service(),
        footprint_service=get_footprint_service(),
        lwf_client=get_lwf_client(),
        plant_filter_service=get_plant_filter_service(),
        placement_service=get_placement_service(),
    )
