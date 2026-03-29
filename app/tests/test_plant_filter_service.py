from app.models.plant_models import PlantFilterSet
from app.services.plant_filter_service import PlantFilterService


def test_apply_filters_matches_light_and_water() -> None:
    service = PlantFilterService()
    plants = [
        {
            "id": "1",
            "commonName": "A",
            "values": [
                {"attributeName": "Light Needs", "resolved": {"value": "Full Sun"}},
                {"attributeName": "Water Amount", "resolved": {"value": "Low"}},
            ],
        },
        {
            "id": "2",
            "commonName": "B",
            "values": [
                {"attributeName": "Light Needs", "resolved": {"value": "Shade"}},
                {"attributeName": "Water Amount", "resolved": {"value": "High"}},
            ],
        },
    ]

    result = service.apply_filters(plants, PlantFilterSet(light=["Full Sun"], water=["Low"]))
    assert len(result) == 1
    assert result[0]["id"] == "1"
