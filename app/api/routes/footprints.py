from fastapi import APIRouter, Depends, Query

from app.dependencies import get_footprint_service, get_geocoding_service
from app.models.address_models import GeocodeResult
from app.models.footprint_models import FootprintResult
from app.services.footprint_match_service import FootprintMatchService
from app.services.geocoding_service import GeocodingService

router = APIRouter(prefix="/v1/footprint", tags=["footprint"])


@router.get("", response_model=FootprintResult)
def get_footprint(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    include_secondary: bool = False,
    service: FootprintMatchService = Depends(get_footprint_service),
) -> FootprintResult:
    return service.get_footprint(lat=lat, lon=lon, include_secondary=include_secondary)


@router.get("/by-address", response_model=FootprintResult)
async def get_footprint_by_address(
    address: str,
    geocoder: GeocodingService = Depends(get_geocoding_service),
    service: FootprintMatchService = Depends(get_footprint_service),
) -> FootprintResult:
    geocode: GeocodeResult = await geocoder.geocode(address)
    return service.get_footprint(lat=geocode.lat, lon=geocode.lon)
