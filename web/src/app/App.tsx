import { AddressForm } from "../components/AddressForm";
import { BuildingDiagram } from "../components/BuildingDiagram";
import { ErrorModal } from "../components/ErrorModal";
import { FilterPanel } from "../components/FilterPanel";
import { Legend } from "../components/Legend";
import { PlantResultsList } from "../components/PlantResultsList";
import { StatusPanel } from "../components/StatusPanel";
import { useSitePlan } from "../hooks/useSitePlan";

const APP_VERSION = "0.1.45";

export function App() {
  const sitePlan = useSitePlan();

  return (
    <div className="shell shell-wide">
      <div className="brand-lockup" aria-label="Landscaper logo">
        <svg viewBox="0 0 170 84" className="brand-mark" role="img" aria-hidden="true">
          <g fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 52c-12 0-19-8-19-18 0-11 8-19 20-20 5-10 16-14 28-14 21 0 37 13 40 31 12-1 22 7 22 19 0 12-10 21-22 21H21Z" />
            <path d="M50 71c12-1 24-1 36 0" />
            <path d="M68 22v39" />
            <path d="M68 39 52 27" />
            <path d="M68 44 47 44" />
            <path d="M68 38 86 28" />
            <path d="M68 45 90 45" />
          </g>
        </svg>
        <span className="brand-wordmark">Landscaper</span>
      </div>
      <div className="floating-version">v{APP_VERSION}</div>
      <ErrorModal message={sitePlan.errorMessage} onClose={sitePlan.clearError} />
      <section className="top-grid">
        <div className="top-left stack">
          <div className="hero">
            <p className="eyebrow">Living with Fire</p>
            <h1>Landscaper</h1>
            <p className="lede">
              Find mapped structures on a property, inspect planting zones around each footprint,
              and then request fire-smart plant suggestions when you are ready.
            </p>
          </div>
          <AddressForm
            onSubmit={sitePlan.findProperty}
            isLoading={sitePlan.isFindingProperty}
            disabled={sitePlan.isLoading}
          />
        </div>
        <div className="top-right">
          <StatusPanel status={sitePlan.status} rawData={sitePlan.rawData} />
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
            onSuggestPlants={sitePlan.suggestPlants}
            disabled={!sitePlan.address}
            isLoading={sitePlan.isSuggestingPlants}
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
