from __future__ import annotations

import duckdb


class AreaService:
    @staticmethod
    def square_feet_from_m2(area_m2: float) -> float:
        return round(area_m2 * 10.7639, 2)

    @staticmethod
    def compute_area_m2(geometry_geojson: dict) -> float:
        conn = duckdb.connect()
        conn.execute("INSTALL spatial;")
        conn.execute("LOAD spatial;")
        query = """
        SELECT ST_Area_Spheroid(
            ST_GeomFromGeoJSON(?)
        ) AS area_m2
        """
        result = conn.execute(query, [geometry_geojson]).fetchone()
        conn.close()
        return round(float(result[0]), 2)
