from __future__ import annotations

import json
import logging
import os
import shutil
import select
import subprocess
import tempfile
import time
from typing import Any, Optional

from shapely.geometry import Point, mapping, shape

from app.core.config import Settings
from app.services.area_service import AreaService

logger = logging.getLogger(__name__)


class OvertureDownloadError(RuntimeError):
    def __init__(self, message: str, debug: dict[str, Any]) -> None:
        super().__init__(message)
        self.debug = debug


class OvertureService:
    def __init__(self, settings: Settings, area_service: Optional[AreaService] = None) -> None:
        self.settings = settings
        self.area_service = area_service or AreaService()

    def make_bbox(self, lon: float, lat: float, delta: float) -> tuple[float, float, float, float]:
        west = lon - delta
        south = lat - delta
        east = lon + delta
        north = lat + delta
        return (west, south, east, north)

    def cli_available(self) -> tuple[bool, str]:
        executable = self.settings.overture_cli_executable
        if os.path.sep in executable and os.path.exists(executable):
            return True, executable

        found = shutil.which(executable)
        if found:
            return True, found
        return False, executable

    def query_candidates(self, lat: float, lon: float, delta: float) -> list[dict[str, Any]]:
        payload = self.fetch_geojson_debug(lat=lat, lon=lon, delta=delta)
        if payload.get("error"):
            logger.warning("Overture query failed: %s", payload["error"])
            return []
        return self._candidates_from_payload(payload.get("raw_payload", {}), lat=lat, lon=lon, delta=delta)

    def fetch_geojson_debug(self, lat: float, lon: float, delta: float) -> dict[str, Any]:
        bbox = self.make_bbox(lon=lon, lat=lat, delta=delta)
        try:
            payload = self._download_geojson(bbox)
            features = payload.get("features", [])
            return {
                "bbox": bbox,
                "feature_count": len(features),
                "feature_ids": [
                    str((feature.get("properties") or {}).get("id", feature.get("id", "")))
                    for feature in features[:10]
                ],
                "command_debug": payload.get("_command_debug", {}),
                "raw_payload": payload,
            }
        except OvertureDownloadError as exc:
            return {
                "bbox": bbox,
                "feature_count": 0,
                "feature_ids": [],
                "error": str(exc),
                "error_type": type(exc).__name__,
                "command_debug": exc.debug,
                "raw_payload": {},
            }
        except Exception as exc:
            return {
                "bbox": bbox,
                "feature_count": 0,
                "feature_ids": [],
                "error": str(exc),
                "error_type": type(exc).__name__,
                "raw_payload": {},
            }

    def _candidates_from_payload(
        self,
        payload: dict[str, Any],
        lat: float,
        lon: float,
        delta: float,
    ) -> list[dict[str, Any]]:
        features = payload.get("features", [])
        if not features:
            return []
        point = Point(lon, lat)
        results: list[dict[str, Any]] = []

        for feature in features:
            geometry_geojson = feature.get("geometry")
            properties = feature.get("properties") or {}
            if geometry_geojson is None:
                continue
            try:
                geometry = shape(geometry_geojson)
            except Exception:
                continue

            if geometry.is_empty or geometry.geom_type not in {"Polygon", "MultiPolygon"}:
                continue

            contains_point = geometry.contains(point)
            representative = geometry.representative_point()
            centroid_distance_m = self.area_service.distance_meters(
                lon,
                lat,
                representative.x,
                representative.y,
            )

            # Keep the simple nearest-boundary fallback from the reference flow.
            edge_distance_degrees = geometry.distance(point)
            edge_distance_m = edge_distance_degrees * 111_320

            results.append(
                {
                    "id": str(properties.get("id", feature.get("id", ""))),
                    "geometry_geojson": geometry_geojson,
                    "properties": {
                        key: properties.get(key)
                        for key in (
                            "id",
                            "bbox",
                            "class",
                            "subtype",
                            "height",
                            "num_floors",
                            "num_floors_underground",
                            "min_floor",
                            "min_height",
                            "has_parts",
                            "is_underground",
                            "roof_shape",
                            "roof_height",
                            "roof_material",
                            "roof_color",
                            "facade_material",
                            "facade_color",
                            "names",
                            "sources",
                            "level",
                            "version",
                        )
                        if key in properties
                    },
                    "contains_point": contains_point,
                    "distance_meters": round(centroid_distance_m, 2),
                    "edge_distance_meters": round(edge_distance_m, 2),
                    "area_m2": round(self.area_service.compute_area_m2_from_shape(geometry), 2),
                    "query_delta": delta,
                }
            )

        return results

    def _download_geojson(self, bbox: tuple[float, float, float, float]) -> dict[str, Any]:
        bbox_arg = ",".join(f"{value:.7f}" for value in bbox)
        output_path = ""

        try:
            with tempfile.NamedTemporaryFile(suffix=".geojson", delete=False) as handle:
                output_path = handle.name
            command = self._build_download_command(bbox_arg, output_path)
            stdout, stderr, returncode = self._run_command_with_terminal(command, output_path=output_path)
            if returncode != 0:
                raise RuntimeError(
                    f"Overture CLI failed with exit code {returncode}: {stderr or stdout}"
                )
            payload = json.loads(stdout)
            payload["_command_debug"] = {
                "command": command,
                "stdout": stdout[:4000],
                "stderr": stderr[:4000],
                "bbox": bbox,
                "output_path": output_path,
            }
            return payload
        except TimeoutError as exc:
            raise OvertureDownloadError(
                f"Overture CLI timed out after {self.settings.overture_cli_timeout_seconds}s for bbox {bbox_arg}",
                {
                    "command": command,
                    "bbox": bbox,
                    "output_path": output_path,
                    "partial_output": self._inspect_output_file(output_path),
                },
            ) from exc
        finally:
            if output_path:
                try:
                    os.unlink(output_path)
                except OSError:
                    pass

    def _build_download_command(self, bbox_arg: str, output_path: str) -> list[str]:
        return [
            self.settings.overture_cli_executable,
            bbox_arg,
            output_path,
        ]

    def _run_command_with_terminal(
        self,
        command: list[str],
        output_path: Optional[str] = None,
    ) -> tuple[str, str, int]:
        wrapped_command = command
        if not command[0].endswith("overture_download.sh"):
            script_executable = "/usr/bin/script" if os.path.exists("/usr/bin/script") else shutil.which("script")
            if not script_executable:
                raise RuntimeError("script executable not found for terminal-backed Overture execution")
            wrapped_command = [script_executable, "-q", "/dev/null", *command]
        process = subprocess.Popen(
            wrapped_command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=False,
            close_fds=True,
        )
        assert process.stdout is not None
        assert process.stderr is not None
        os.set_blocking(process.stdout.fileno(), False)
        os.set_blocking(process.stderr.fileno(), False)

        stdout_chunks: list[bytes] = []
        stderr_chunks: list[bytes] = []
        deadline = None
        if self.settings.overture_cli_timeout_seconds > 0:
            deadline = self.settings.overture_cli_timeout_seconds + time.monotonic()

        while True:
            if deadline is not None and time.monotonic() > deadline:
                stdout_text = b"".join(stdout_chunks).decode("utf-8", errors="replace")
                stderr_text = b"".join(stderr_chunks).decode("utf-8", errors="replace")
                completed_json = self._extract_complete_json(stdout_text, output_path)
                process.kill()
                if completed_json is not None:
                    return completed_json, self._clean_terminal_output(stderr_text), 0
                raise TimeoutError("Terminal-backed command timeout exceeded")

            ready, _, _ = select.select(
                [process.stdout.fileno(), process.stderr.fileno()],
                [],
                [],
                0.2,
            )
            for fd in ready:
                try:
                    chunk = os.read(fd, 65536)
                except BlockingIOError:
                    chunk = b""
                if not chunk:
                    continue
                if fd == process.stdout.fileno():
                    stdout_chunks.append(chunk)
                else:
                    stderr_chunks.append(chunk)

            stdout_text = b"".join(stdout_chunks).decode("utf-8", errors="replace")
            completed_json = self._extract_complete_json(stdout_text, output_path)
            if completed_json is not None:
                process.terminate()
                try:
                    process.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    process.kill()
                stderr_text = b"".join(stderr_chunks).decode("utf-8", errors="replace")
                return completed_json, self._clean_terminal_output(stderr_text), 0

            if process.poll() is not None:
                stdout_text = b"".join(stdout_chunks).decode("utf-8", errors="replace")
                stderr_text = b"".join(stderr_chunks).decode("utf-8", errors="replace")
                completed_json = self._extract_complete_json(stdout_text, output_path)
                return completed_json or "", self._clean_terminal_output(stderr_text), process.returncode

    @staticmethod
    def _extract_complete_json(
        output: str,
        output_path: Optional[str] = None,
    ) -> Optional[str]:
        if output_path and os.path.exists(output_path):
            try:
                with open(output_path, "r", encoding="utf-8", errors="replace") as handle:
                    file_payload = OvertureService._clean_terminal_output(handle.read())
            except OSError:
                file_payload = ""
            if file_payload:
                try:
                    json_start = file_payload.find("{")
                    if json_start == -1:
                        raise json.JSONDecodeError("No JSON object found", file_payload, 0)
                    _, offset = json.JSONDecoder().raw_decode(file_payload[json_start:])
                except json.JSONDecodeError:
                    recovered = OvertureService._recover_partial_feature_collection(file_payload)
                    if recovered is not None:
                        return recovered
                else:
                    return file_payload[json_start : json_start + offset]

        output = OvertureService._clean_terminal_output(output)
        json_start = output.find("{")
        if json_start == -1:
            return None
        candidate = output[json_start:]
        try:
            _, offset = json.JSONDecoder().raw_decode(candidate)
        except json.JSONDecodeError:
            return OvertureService._recover_partial_feature_collection(candidate)
        return candidate[:offset]

    @staticmethod
    def _clean_terminal_output(output: str) -> str:
        return (
            output.replace("\r\n", "\n")
            .replace("\r", "\n")
            .replace("\x08", "")
            .replace("^D", "")
            .strip()
        )

    @staticmethod
    def _recover_partial_feature_collection(payload: str) -> Optional[str]:
        cleaned = OvertureService._clean_terminal_output(payload)
        features_key = '"features"'
        features_pos = cleaned.find(features_key)
        if features_pos == -1:
            return None
        array_start = cleaned.find("[", features_pos)
        if array_start == -1:
            return None

        decoder = json.JSONDecoder()
        index = array_start + 1
        features: list[Any] = []
        length = len(cleaned)

        while index < length:
            while index < length and cleaned[index] in " \n\r\t,":
                index += 1
            if index >= length or cleaned[index] == "]":
                break
            try:
                feature, offset = decoder.raw_decode(cleaned[index:])
            except json.JSONDecodeError:
                break
            features.append(feature)
            index += offset

        if not features:
            return None

        return json.dumps({"type": "FeatureCollection", "features": features})

    def _inspect_output_file(self, output_path: str) -> dict[str, Any]:
        if not output_path or not os.path.exists(output_path):
            return {"exists": False}
        try:
            raw = open(output_path, "r", encoding="utf-8", errors="replace").read()
        except OSError as exc:
            return {"exists": True, "read_error": str(exc)}

        cleaned = self._clean_terminal_output(raw)
        parsed = self._extract_complete_json("", output_path)
        return {
            "exists": True,
            "size_bytes": os.path.getsize(output_path),
            "raw_prefix": raw[:500],
            "cleaned_prefix": cleaned[:500],
            "parsed_json_prefix": parsed[:500] if parsed else None,
        }
