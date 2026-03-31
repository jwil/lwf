import type { Plant } from "../lib/types";

type Props = {
  plants: Plant[];
  selectedPlantId: string | null;
  onSelect: (plantId: string) => void;
};

export function PlantResultsList({ plants, selectedPlantId, onSelect }: Props) {
  return (
    <section className="card stack">
      <div className="section-heading">
        <h2>Recommendations</h2>
        <span>{plants.length}</span>
      </div>
      <div className="plant-list">
        {plants.length === 0 ? (
          <p className="empty-copy">Use Suggest Plants after finding a property to load recommendations.</p>
        ) : null}
        {plants.map((plant) => (
          <button
            key={plant.id}
            type="button"
            className={plant.id === selectedPlantId ? "plant-card selected" : "plant-card"}
            onClick={() => onSelect(plant.id)}
          >
            <div>
              <strong>{plant.common_name}</strong>
              {plant.scientific_name ? <p>{plant.scientific_name}</p> : null}
            </div>
            <p>{plant.risk_reduction ?? "Initial fire-smart candidate."}</p>
          </button>
        ))}
      </div>
    </section>
  );
}
