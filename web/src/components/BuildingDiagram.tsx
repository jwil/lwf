import type { PointerEvent as ReactPointerEvent } from "react";
import { useRef, useState } from "react";
import type { Plant, SitePlanResponse } from "../lib/types";

type Props = {
  diagram: SitePlanResponse | null;
  plants: Plant[];
  selectedPlantId: string | null;
  onPlantMove: (plantId: string, x: number, y: number) => void;
  onSelectPlant: (plantId: string) => void;
};

export function BuildingDiagram({
  diagram,
  plants,
  selectedPlantId,
  onPlantMove,
  onSelectPlant,
}: Props) {
  const svgRef = useRef<SVGSVGElement | null>(null);
  const [draggingId, setDraggingId] = useState<string | null>(null);

  const width = diagram?.diagram.width ?? 900;
  const height = diagram?.diagram.height ?? 700;
  const buildingFound = Boolean(diagram?.footprint.building_found);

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
        <div className="stats">
          <strong>{diagram?.footprint.footprint_area_sqft?.toFixed(0) ?? "--"} sqft</strong>
        </div>
      </header>
      <svg
        ref={svgRef}
        viewBox={`0 0 ${width} ${height}`}
        className="workspace"
        onPointerMove={onPointerMove}
        onPointerUp={() => setDraggingId(null)}
        onPointerLeave={() => setDraggingId(null)}
      >
        <rect x="0" y="0" width={width} height={height} rx="28" className="workspace-bg" />
        {buildingFound ? (
          <>
            <circle
              cx={width / 2}
              cy={height / 2}
              r={Math.min(width, height) * 0.34}
              className="placement-band"
            />
            {diagram?.footprint.canvas_geometry?.paths.map((path) => (
              <path key={path} d={path} className="building-path" />
            ))}
          </>
        ) : (
          <g className="empty-diagram-state">
            <text x={width / 2} y={(height / 2) - 14} textAnchor="middle">
              No Overture building footprint was found for this address.
            </text>
            <text x={width / 2} y={(height / 2) + 18} textAnchor="middle">
              Plant recommendations can still load, but the site plan is using no matched structure.
            </text>
          </g>
        )}
        {plants.map((plant) =>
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
