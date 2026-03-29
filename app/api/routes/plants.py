from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.dependencies import (
    get_attribute_cache_service,
    get_lwf_client,
    get_plant_filter_service,
)
from app.models.plant_models import PlantFilterSet, PlantRecommendation
from app.services.attribute_cache_service import AttributeCacheService
from app.services.lwf_client import LwfClient
from app.services.plant_filter_service import PlantFilterService

router = APIRouter(prefix="/v1/plants", tags=["plants"])


@router.get("/search", response_model=list[PlantRecommendation])
async def search_plants(
    search: Optional[str] = Query(default=None),
    light: list[str] = Query(default=[]),
    water: list[str] = Query(default=[]),
    flammability: list[str] = Query(default=[]),
    deer_resistance: Optional[bool] = Query(default=None),
    include_images: bool = True,
    max_results: int = 12,
    lwf_client: LwfClient = Depends(get_lwf_client),
    filter_service: PlantFilterService = Depends(get_plant_filter_service),
) -> list[PlantRecommendation]:
    payload = await lwf_client.search_plants(search=search, include_images=include_images)
    data = payload.get("data", payload)
    plants = data if isinstance(data, list) else data.get("plants", [])
    filtered = filter_service.apply_filters(
        plants,
        PlantFilterSet(
            light=light,
            water=water,
            flammability=flammability,
            deer_resistance=deer_resistance,
            include_images=include_images,
            max_results=max_results,
        ),
    )
    return [filter_service.to_recommendation(plant) for plant in filtered]


@router.get("/filters")
async def get_filter_metadata(
    attribute_cache_service: AttributeCacheService = Depends(get_attribute_cache_service),
) -> list[dict]:
    return await attribute_cache_service.get_filter_metadata()
