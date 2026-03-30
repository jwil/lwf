from __future__ import annotations

from pyproj import Geod
from shapely.geometry import shape


class AreaService:
    def __init__(self) -> None:
        self.geod = Geod(ellps="WGS84")

    @staticmethod
    def square_feet_from_m2(area_m2: float) -> float:
        return round(area_m2 * 10.7639, 2)

    def compute_area_m2(self, geometry_geojson: dict) -> float:
        return round(self.compute_area_m2_from_shape(shape(geometry_geojson)), 2)

    def compute_area_m2_from_shape(self, geometry) -> float:
        area, _ = self.geod.geometry_area_perimeter(geometry)
        return abs(area)

    def distance_meters(self, lon1: float, lat1: float, lon2: float, lat2: float) -> float:
        _, _, distance = self.geod.inv(lon1, lat1, lon2, lat2)
        return distance
