from app.services.area_service import AreaService
from app.services.footprint_match_service import FootprintMatchService


class StubOvertureService:
    class settings:
        overture_bbox_delta = 0.0006

    def __init__(self, candidates_by_delta):
        self.candidates_by_delta = candidates_by_delta

    def fetch_geojson_debug(self, lat: float, lon: float, delta: float):
        return {"raw_payload": {"features": self.candidates_by_delta.get(delta, [])}}

    def _candidates_from_payload(self, payload, lat: float, lon: float, delta: float):
        return payload.get("features", [])


def test_selects_viable_candidate_from_expanded_bbox() -> None:
    geometry = {
        "type": "Polygon",
        "coordinates": [[[-122.0, 42.0], [-122.0, 42.001], [-121.999, 42.001], [-121.999, 42.0], [-122.0, 42.0]]],
    }
    service = FootprintMatchService(
        overture_service=StubOvertureService(
            {
                0.0006: [
                    {
                        "id": "shed",
                        "geometry_geojson": geometry,
                        "contains_point": True,
                        "distance_meters": 8.0,
                        "edge_distance_meters": 6.0,
                        "area_m2": 12.0,
                        "query_delta": 0.0006,
                    },
                    {
                        "id": "house",
                        "geometry_geojson": geometry,
                        "contains_point": True,
                        "distance_meters": 15.0,
                        "edge_distance_meters": 9.0,
                        "area_m2": 120.0,
                        "query_delta": 0.0006,
                    },
                ],
            }
        ),
        area_service=AreaService(),
    )

    result = service.get_footprint(42.0, -122.0)
    assert result.building_found is True
    assert result.query_delta_used == 0.0006
    assert result.candidate_debug[0].id == "shed"
