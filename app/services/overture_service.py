from __future__ import annotations

import json
from typing import Any

import duckdb

from app.core.config import Settings


class OvertureService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @property
    def buildings_path(self) -> str:
        return (
            "s3://overturemaps-us-west-2/"
            f"release/{self.settings.overture_release}/theme=buildings/type=building/*"
        )

    def query_candidates(self, lat: float, lon: float) -> list[dict[str, Any]]:
        delta = self.settings.overture_bbox_delta
        conn = duckdb.connect()
        conn.execute("INSTALL spatial;")
        conn.execute("INSTALL httpfs;")
        conn.execute("LOAD spatial;")
        conn.execute("LOAD httpfs;")
        conn.execute(f"SET s3_region='{self.settings.overture_s3_region}';")

        query = """
        WITH candidates AS (
            SELECT
                id,
                ST_AsGeoJSON(geometry) AS geometry_geojson,
                ST_Intersects(
                    geometry,
                    ST_Point(?, ?)
                ) AS contains_point,
                ST_Distance_Sphere(
                    ST_Centroid(geometry),
                    ST_Point(?, ?)
                ) AS distance_meters
            FROM read_parquet(?)
            WHERE
                bbox.xmin <= ? AND bbox.xmax >= ? AND
                bbox.ymin <= ? AND bbox.ymax >= ?
            LIMIT 25
        )
        SELECT * FROM candidates
        ORDER BY contains_point DESC, distance_meters ASC
        """

        rows = conn.execute(
            query,
            [lon, lat, lon, lat, self.buildings_path, lon + delta, lon - delta, lat + delta, lat - delta],
        ).fetchall()
        conn.close()

        results: list[dict[str, Any]] = []
        for row in rows:
            results.append(
                {
                    "id": str(row[0]),
                    "geometry_geojson": json.loads(row[1]),
                    "contains_point": bool(row[2]),
                    "distance_meters": float(row[3]) if row[3] is not None else None,
                }
            )
        return results
