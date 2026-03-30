import pytest

from app.core.config import Settings
from app.services.site_plan_service import SitePlanService


class DummyGeocoder:
    async def geocode(self, address: str):
        raise AssertionError(f"Geocoder should not be called for coordinate input: {address}")


def make_service() -> SitePlanService:
    return SitePlanService(
        settings=Settings(),
        geocoding_service=DummyGeocoder(),
        footprint_service=None,  # type: ignore[arg-type]
        lwf_client=None,  # type: ignore[arg-type]
        plant_filter_service=None,  # type: ignore[arg-type]
        placement_service=None,  # type: ignore[arg-type]
    )


@pytest.mark.anyio
async def test_resolve_input_accepts_lat_lon_pair() -> None:
    service = make_service()
    result = await service._resolve_input("42.1967612978657, -122.7198114980994")
    assert result.provider == "Direct coordinate input"
    assert result.lat == 42.1967612978657
    assert result.lon == -122.7198114980994
