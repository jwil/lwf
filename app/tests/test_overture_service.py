import json

from app.core.config import Settings
from app.services.area_service import AreaService
from app.services.overture_service import OvertureDownloadError, OvertureService


def test_query_candidates_parses_geojson_from_cli(monkeypatch) -> None:
    payload = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[-122.0, 42.0], [-122.0, 42.001], [-121.999, 42.001], [-121.999, 42.0], [-122.0, 42.0]]],
                },
                "properties": {
                    "id": "feature-123",
                },
            }
        ],
    }

    def fake_run_with_terminal(self, command, output_path=None):
        import json

        assert command[0] == "/tmp/overture_download.sh"
        assert command[1] == "-122.0001000,41.9999000,-121.9989000,42.0011000"
        assert command[2].endswith(".geojson")
        return json.dumps(payload), "", 0

    monkeypatch.setattr(OvertureService, "_run_command_with_terminal", fake_run_with_terminal)
    settings = Settings(overture_cli_executable="/tmp/overture_download.sh", overture_release="2026-02-18.0")
    service = OvertureService(settings=settings, area_service=AreaService())

    candidates = service.query_candidates(lat=42.0005, lon=-121.9995, delta=0.0006)
    assert len(candidates) == 1
    assert candidates[0]["id"] == "feature-123"
    assert candidates[0]["contains_point"] is True


def test_extract_complete_json_returns_payload() -> None:
    settings = Settings(overture_cli_executable="uvx")
    service = OvertureService(settings=settings, area_service=AreaService())

    stdout = service._extract_complete_json(
        '\r\n^D\b\b{"type":"FeatureCollection","features":[]}\r\n'
    )

    assert stdout == '{"type":"FeatureCollection","features":[]}'


def test_extract_complete_json_ignores_trailing_terminal_noise() -> None:
    settings = Settings(overture_cli_executable="uvx")
    service = OvertureService(settings=settings, area_service=AreaService())

    stdout = service._extract_complete_json(
        '{"type":"FeatureCollection","features":[]}\nSession done on ttys001\n'
    )

    assert stdout == '{"type":"FeatureCollection","features":[]}'


def test_extract_complete_json_prefers_output_file(tmp_path) -> None:
    settings = Settings(overture_cli_executable="uvx")
    service = OvertureService(settings=settings, area_service=AreaService())
    output_path = tmp_path / "buildings.geojson"
    output_path.write_text('{"type":"FeatureCollection","features":[]}', encoding="utf-8")

    stdout = service._extract_complete_json("", str(output_path))

    assert stdout == '{"type":"FeatureCollection","features":[]}'


def test_extract_complete_json_cleans_terminal_noise_from_output_file(tmp_path) -> None:
    settings = Settings(overture_cli_executable="uvx")
    service = OvertureService(settings=settings, area_service=AreaService())
    output_path = tmp_path / "buildings.geojson"
    output_path.write_text('^D\b\b{"type":"FeatureCollection","features":[]}', encoding="utf-8")

    stdout = service._extract_complete_json("", str(output_path))

    assert stdout == '{"type":"FeatureCollection","features":[]}'


def test_fetch_geojson_debug_includes_partial_output_on_timeout(monkeypatch, tmp_path) -> None:
    partial_path = tmp_path / "partial.geojson"
    partial_path.write_text('^D\b\b{"type":"FeatureCollection","features":[', encoding="utf-8")

    def fake_download(self, bbox):
        raise OvertureDownloadError(
            "timed out",
            {"output_path": str(partial_path), "partial_output": self._inspect_output_file(str(partial_path))},
        )

    monkeypatch.setattr(OvertureService, "_download_geojson", fake_download)
    service = OvertureService(settings=Settings(overture_cli_executable="uvx"), area_service=AreaService())

    debug = service.fetch_geojson_debug(lat=42.0, lon=-122.0, delta=0.0003)

    assert debug["error"] == "timed out"
    assert debug["command_debug"]["partial_output"]["exists"] is True
    assert debug["command_debug"]["partial_output"]["size_bytes"] > 0


def test_extract_complete_json_recovers_partial_feature_collection(tmp_path) -> None:
    settings = Settings(overture_cli_executable="uvx")
    service = OvertureService(settings=settings, area_service=AreaService())
    output_path = tmp_path / "partial.geojson"
    output_path.write_text(
        '^D\b\b{"type":"FeatureCollection","features":[{"type":"Feature","geometry":{"type":"Polygon","coordinates":[[[-122.0,42.0],[-122.0,42.1],[-121.9,42.1],[-121.9,42.0],[-122.0,42.0]]]},"properties":{"id":"feature-1"}},{"type":"Feature","geometry":{"type":"Polygon","coordinates":[[[-123.0,43.0],[-123.0,43.1],[-122.9,43.1],[-122.9,43.0],[-123.0,43.0]]]},"properties":{"id":"feature-2"}}',
        encoding="utf-8",
    )

    stdout = service._extract_complete_json("", str(output_path))
    payload = json.loads(stdout)

    assert payload["type"] == "FeatureCollection"
    assert len(payload["features"]) == 2
    assert payload["features"][0]["properties"]["id"] == "feature-1"
