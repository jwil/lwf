import type { PointerEvent as ReactPointerEvent } from "react";
import { useEffect, useMemo, useRef, useState } from "react";
import type { CanvasGeometry, Plant, SitePlanResponse } from "../lib/types";

type Props = {
  diagram: SitePlanResponse | null;
  plants: Plant[];
  selectedPlantId: string | null;
  onPlantMove: (plantId: string, x: number, y: number) => void;
  onSelectPlant: (plantId: string) => void;
};

type BuildingShape = {
  id: string;
  label: string;
  paths: string[];
  isPrimary: boolean;
};

const SCENE_FIT_RATIO = 0.5;
const ZOOM_LEVELS = [0.5, 0.75, 1, 1.5, 2];

const ZONE_BANDS = [
  { feet: 50, className: "zone-50" },
  { feet: 40, className: "zone-40" },
  { feet: 30, className: "zone-30" },
  { feet: 20, className: "zone-20" },
  { feet: 10, className: "zone-10" },
];

export function BuildingDiagram({
  diagram,
  plants,
  selectedPlantId,
  onPlantMove,
  onSelectPlant,
}: Props) {
  const svgRef = useRef<SVGSVGElement | null>(null);
  const [draggingId, setDraggingId] = useState<string | null>(null);
  const [focusedBuildingId, setFocusedBuildingId] = useState<string | null>(null);
  const [zoomIndex, setZoomIndex] = useState(2);
  const [zoomOutMode, setZoomOutMode] = useState(false);

  const width = diagram?.diagram.width ?? 900;
  const height = diagram?.diagram.height ?? 700;
  const buildingFound = Boolean(diagram?.footprint.building_found);
  const feetToPixels = diagram?.footprint.feet_to_pixels ?? 0;
  const buildings = useMemo(
    () => buildBuildingShapes(
      diagram?.footprint.canvas_geometry,
      diagram?.footprint.secondary_canvas_geometry ?? [],
    ),
    [diagram],
  );
  const visibleBuildings = focusedBuildingId
    ? buildings.filter((building) => building.id === focusedBuildingId)
    : buildings;
  const sceneTransform = useMemo(
    () =>
      buildSceneTransform(
        visibleBuildings,
        width,
        height,
        diagram?.diagram.padding ?? 60,
        ZOOM_LEVELS[zoomIndex],
      ),
    [visibleBuildings, width, height, diagram, zoomIndex],
  );

  useEffect(() => {
    setFocusedBuildingId(null);
    setZoomIndex(2);
  }, [diagram?.geocode.normalized_address]);

  useEffect(() => {
    const handleKeyChange = (event: KeyboardEvent) => {
      setZoomOutMode(event.altKey || event.ctrlKey);
    };
    const handleBlur = () => setZoomOutMode(false);

    window.addEventListener("keydown", handleKeyChange);
    window.addEventListener("keyup", handleKeyChange);
    window.addEventListener("blur", handleBlur);
    return () => {
      window.removeEventListener("keydown", handleKeyChange);
      window.removeEventListener("keyup", handleKeyChange);
      window.removeEventListener("blur", handleBlur);
    };
  }, []);

  const zoomIn = () => setZoomIndex((current) => Math.min(current + 1, ZOOM_LEVELS.length - 1));
  const zoomOut = () => setZoomIndex((current) => Math.max(current - 1, 0));
  const fitAll = () => {
    setFocusedBuildingId(null);
    setZoomIndex(2);
  };

  const handleBuildingZoom = (buildingId: string) => {
    if (zoomOutMode) {
      setZoomIndex((current) => {
        const next = Math.max(current - 1, 0);
        if (next === 0) {
          setFocusedBuildingId(null);
        }
        return next;
      });
      return;
    }
    setFocusedBuildingId(buildingId);
    zoomIn();
  };

  const onPointerMove = (event: ReactPointerEvent<SVGSVGElement>) => {
    if (!draggingId || !svgRef.current) {
      return;
    }
    const rect = svgRef.current.getBoundingClientRect();
    const x = ((event.clientX - rect.left) / rect.width) * width;
    const y = ((event.clientY - rect.top) / rect.height) * height;
    onPlantMove(draggingId, Number(x.toFixed(2)), Number(y.toFixed(2)));
  };

  return (
    <section className="diagram card">
      <header className="section-heading">
        <div>
          <h2>Property Boundaries</h2>
          <p>{diagram?.geocode.normalized_address ?? "Enter an address to begin."}</p>
        </div>
        <div className="diagram-actions">
          <button type="button" className="secondary" onClick={zoomOut} disabled={zoomIndex === 0}>
            Zoom Out
          </button>
          <button
            type="button"
            className="secondary"
            onClick={zoomIn}
            disabled={!buildingFound || zoomIndex === ZOOM_LEVELS.length - 1}
          >
            Zoom In
          </button>
          <button type="button" className="secondary" onClick={fitAll}>
            Fit All
          </button>
          <div className="stats">
            <strong>{ZOOM_LEVELS[zoomIndex].toFixed(2)}x zoom</strong>
          </div>
        </div>
      </header>
      <svg
        ref={svgRef}
        viewBox={`0 0 ${width} ${height}`}
        className={zoomOutMode ? "workspace zoom-out-mode" : "workspace"}
        onPointerMove={onPointerMove}
        onPointerUp={() => setDraggingId(null)}
        onPointerLeave={() => setDraggingId(null)}
      >
        <rect x="0" y="0" width={width} height={height} rx="28" className="workspace-bg workspace-bg-safe" />
        {buildingFound ? (
          <g transform={sceneTransform}>
            {visibleBuildings.map((building) => (
              <g key={building.id} className="building-group">
                {feetToPixels > 0
                  ? ZONE_BANDS.map((band) => (
                      <g key={`${building.id}-${band.feet}`} className="zone-group">
                        {building.paths.map((path) => (
                          <path
                            key={`${building.id}-${band.feet}-${path}`}
                            d={path}
                            className={`zone-band ${band.className}`}
                            style={{ strokeWidth: `${band.feet * feetToPixels * 2}px` }}
                          />
                        ))}
                      </g>
                    ))
                  : null}
                <g
                  className={zoomOutMode ? "building-hit-target zoom-out" : "building-hit-target"}
                  onClick={() => handleBuildingZoom(building.id)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(event) => {
                    if (event.key === "Enter" || event.key === " ") {
                      event.preventDefault();
                      handleBuildingZoom(building.id);
                    }
                  }}
                >
                  {building.paths.map((path) => (
                    <path
                      key={`${building.id}-${path}`}
                      d={path}
                      className={building.isPrimary ? "building-path primary" : "building-path secondary"}
                    />
                  ))}
                </g>
                <text className="building-label" x={labelX(building)} y={labelY(building)}>
                  {building.label}
                </text>
              </g>
            ))}
          </g>
        ) : (
          <g className="empty-diagram-state">
            <text x={width / 2} y={(height / 2) - 14} textAnchor="middle">
              No Overture building footprint was found for this address.
            </text>
            <text x={width / 2} y={(height / 2) + 18} textAnchor="middle">
              Find the property first, then use Suggest Plants after a structure match is available.
            </text>
          </g>
        )}
        {focusedBuildingId === null &&
          plants.map((plant) =>
            plant.placement ? (
              <g
                key={plant.id}
                transform={`translate(${plant.placement.x}, ${plant.placement.y})`}
                className={plant.id === selectedPlantId ? "plant-icon selected" : "plant-icon"}
                onPointerDown={(event) => {
                  event.preventDefault();
                  setDraggingId(plant.id);
                  onSelectPlant(plant.id);
                }}
                onClick={() => onSelectPlant(plant.id)}
              >
                <circle r="18" />
                <text y="5" textAnchor="middle">
                  {plant.common_name.slice(0, 1)}
                </text>
              </g>
            ) : null,
          )}
      </svg>
      <div className="disclaimers">
        {buildingFound ? (
          <p>
            Structures in the current Overture query are shown to scale. Click a structure to zoom in,
            or hold Option/Control while clicking to zoom out. Fit All resets the full property view.
          </p>
        ) : null}
        {!buildingFound && diagram ? (
          <p>
            No building match was found in the current Overture query for this address, so no
            footprint outline could be drawn.
          </p>
        ) : null}
        {diagram?.disclaimers.map((item) => (
          <p key={item}>{item}</p>
        ))}
      </div>
    </section>
  );
}

function buildBuildingShapes(
  primaryGeometry?: CanvasGeometry | null,
  secondaryGeometries: CanvasGeometry[] = [],
): BuildingShape[] {
  const buildings: BuildingShape[] = [];
  if (primaryGeometry?.paths.length) {
    buildings.push({
      id: "primary-1",
      label: "Primary structure",
      paths: primaryGeometry.paths,
      isPrimary: true,
    });
  }
  secondaryGeometries.forEach((geometry, index) => {
    if (!geometry.paths.length) {
      return;
    }
    buildings.push({
      id: `secondary-${index + 1}`,
      label: `Structure ${index + 2}`,
      paths: geometry.paths,
      isPrimary: false,
    });
  });
  return buildings;
}

function buildSceneTransform(
  buildings: BuildingShape[],
  width: number,
  height: number,
  padding: number,
  zoomMultiplier: number,
): string {
  if (!buildings.length) {
    return "";
  }

  const bounds = getBounds(buildings.flatMap((building) => building.paths));
  if (!bounds) {
    return "";
  }

  const boundsWidth = Math.max(bounds.maxX - bounds.minX, 1);
  const boundsHeight = Math.max(bounds.maxY - bounds.minY, 1);
  const targetWidth = Math.max(width - (padding * 2), 1);
  const targetHeight = Math.max(height - (padding * 2), 1);
  const scale =
    Math.min(targetWidth / boundsWidth, targetHeight / boundsHeight) * SCENE_FIT_RATIO * zoomMultiplier;
  const offsetX = padding + ((targetWidth - (boundsWidth * scale)) / 2) - (bounds.minX * scale);
  const offsetY = padding + ((targetHeight - (boundsHeight * scale)) / 2) - (bounds.minY * scale);

  return `matrix(${scale} 0 0 ${scale} ${offsetX} ${offsetY})`;
}

function getBounds(paths: string[]): { minX: number; minY: number; maxX: number; maxY: number } | null {
  const points = paths.flatMap(extractPoints);
  if (!points.length) {
    return null;
  }
  return {
    minX: Math.min(...points.map(([x]) => x)),
    minY: Math.min(...points.map(([, y]) => y)),
    maxX: Math.max(...points.map(([x]) => x)),
    maxY: Math.max(...points.map(([, y]) => y)),
  };
}

function extractPoints(path: string): Array<[number, number]> {
  return Array.from(path.matchAll(/[ML](-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/g))
    .map((match) => [Number(match[1]), Number(match[2])] as [number, number])
    .filter(([x, y]) => Number.isFinite(x) && Number.isFinite(y));
}

function labelX(building: BuildingShape): number {
  const bounds = getBounds(building.paths);
  return bounds ? (bounds.minX + bounds.maxX) / 2 : 0;
}

function labelY(building: BuildingShape): number {
  const bounds = getBounds(building.paths);
  return bounds ? bounds.minY - 14 : 0;
}
