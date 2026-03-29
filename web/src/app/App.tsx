import { AddressForm } from "../components/AddressForm";
import { BuildingDiagram } from "../components/BuildingDiagram";
import { FilterPanel } from "../components/FilterPanel";
import { Legend } from "../components/Legend";
import { PlantResultsList } from "../components/PlantResultsList";
import { useSitePlan } from "../hooks/useSitePlan";

export function App() {
  const sitePlan = useSitePlan();

  return (
    <div className="shell">
      <aside className="left-panel">
        <div className="hero">
          <p className="eyebrow">Living with Fire</p>
          <h1>Site Planner</h1>
          <p className="lede">
            Estimate a home footprint, filter fire-smart plants, and arrange a starter
            landscape plan around the primary structure.
          </p>
        </div>
        <AddressForm onSubmit={sitePlan.generate} isLoading={sitePlan.isLoading} />
        <FilterPanel
          filters={sitePlan.filters}
          metadata={sitePlan.filterMetadata}
          onChange={sitePlan.updateFilters}
          onApply={sitePlan.regenerate}
          disabled={!sitePlan.address}
        />
        <PlantResultsList
          plants={sitePlan.plants}
          selectedPlantId={sitePlan.selectedPlantId}
          onSelect={sitePlan.selectPlant}
        />
      </aside>
      <main className="canvas-panel">
        <Legend />
        <BuildingDiagram
          diagram={sitePlan.diagram}
          plants={sitePlan.plants}
          selectedPlantId={sitePlan.selectedPlantId}
          onPlantMove={sitePlan.movePlant}
          onSelectPlant={sitePlan.selectPlant}
        />
      </main>
    </div>
  );
}
