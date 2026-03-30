import { AddressForm } from "../components/AddressForm";
import { BuildingDiagram } from "../components/BuildingDiagram";
import { ErrorModal } from "../components/ErrorModal";
import { FilterPanel } from "../components/FilterPanel";
import { Legend } from "../components/Legend";
import { PlantResultsList } from "../components/PlantResultsList";
import { StatusPanel } from "../components/StatusPanel";
import { useSitePlan } from "../hooks/useSitePlan";

const APP_VERSION = "0.1.35";

export function App() {
  const sitePlan = useSitePlan();

  return (
    <div className="shell shell-wide">
      <ErrorModal message={sitePlan.errorMessage} onClose={sitePlan.clearError} />
      <section className="top-grid">
        <div className="top-left stack">
          <div className="hero">
            <p className="eyebrow">Living with Fire</p>
            <h1>Landscaper</h1>
            <p className="lede">
              Estimate a home footprint, filter fire-smart plants, and arrange a starter
              landscape plan around the primary structure.
            </p>
          </div>
          <AddressForm onSubmit={sitePlan.generate} isLoading={sitePlan.isLoading} />
        </div>
        <div className="top-spacer" />
        <div className="top-right">
          <StatusPanel version={APP_VERSION} status={sitePlan.status} rawData={sitePlan.rawData} />
        </div>
      </section>
      <section className="boundaries-row">
        <BuildingDiagram
          diagram={sitePlan.diagram}
          plants={sitePlan.plants}
          selectedPlantId={sitePlan.selectedPlantId}
          onPlantMove={sitePlan.movePlant}
          onSelectPlant={sitePlan.selectPlant}
        />
      </section>
      <main className="bottom-grid">
        <div className="bottom-panel">
          <Legend />
        </div>
        <div className="bottom-panel">
          <FilterPanel
            filters={sitePlan.filters}
            metadata={sitePlan.filterMetadata}
            onChange={sitePlan.updateFilters}
            onApply={sitePlan.regenerate}
            disabled={!sitePlan.address}
          />
        </div>
        <div className="bottom-panel">
          <PlantResultsList
            plants={sitePlan.plants}
            selectedPlantId={sitePlan.selectedPlantId}
            onSelect={sitePlan.selectPlant}
          />
        </div>
      </main>
    </div>
  );
}
