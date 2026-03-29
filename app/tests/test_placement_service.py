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
