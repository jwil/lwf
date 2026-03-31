from app.core.config import Settings
from app.models.plant_models import PlantAttribute, PlantRecommendation
from app.models.site_plan_models import DiagramViewBox
from app.services.placement_service import PlacementService


def test_place_plants_adds_positions() -> None:
    service = PlacementService(Settings())
    plants = [
        PlantRecommendation(
            id="1",
            common_name="Plant One",
            attributes=[
                PlantAttribute(
                    name="Idaho Database--minimum planting distance in feet on flat terrain",
                    display_value="8",
                )
            ],
        )
    ]
    result = service.place_plants(plants, DiagramViewBox(width=900, height=700, padding=60))
    assert result[0].placement is not None
    assert result[0].placement.setback_feet == 8.0


def test_geometries_to_canvas_returns_multiple_structures_and_scale() -> None:
    service = PlacementService(Settings())
    geometries = [
        {
            "type": "Polygon",
            "coordinates": [[[-122.0, 42.0], [-122.0, 42.001], [-121.999, 42.001], [-121.999, 42.0], [-122.0, 42.0]]],
        },
        {
            "type": "Polygon",
            "coordinates": [[[-121.998, 42.0], [-121.998, 42.001], [-121.997, 42.001], [-121.997, 42.0], [-121.998, 42.0]]],
        },
    ]

    canvas_geometries, feet_to_pixels = service.geometries_to_canvas(geometries)

    assert len(canvas_geometries) == 2
    assert canvas_geometries[0].paths
    assert canvas_geometries[1].paths
    assert feet_to_pixels > 0
