import type { FilterMetadata, SiteFilters } from "../lib/types";

type Props = {
  filters: SiteFilters;
  metadata: FilterMetadata[];
  onChange: (filters: SiteFilters) => void;
  onApply: () => void;
  disabled: boolean;
};

const LIGHT_OPTIONS = ["Full Sun", "Part Sun/Part Shade", "Shade"];
const WATER_OPTIONS = ["Low", "Moderate", "High"];
const FLAMMABILITY_OPTIONS = ["Low", "Moderate", "High"];

export function FilterPanel({ filters, metadata, onChange, onApply, disabled }: Props) {
  const toggleValue = (key: "light" | "water" | "flammability", value: string) => {
    const current = filters[key];
    const next = current.includes(value) ? current.filter((item) => item !== value) : [...current, value];
    onChange({ ...filters, [key]: next });
  };

  const metadataValues = (name: string, fallback: string[]) => {
    const values = metadata.find((item) => item.name === name)?.valuesAllowed;
    if (!Array.isArray(values)) {
      return fallback;
    }
    const cleaned = values.filter((value): value is string => typeof value === "string" && value.length > 0);
    return cleaned.length > 0 ? cleaned : fallback;
  };

  return (
    <section className="card stack">
      <div className="section-heading">
        <h2>Filters</h2>
        <button type="button" className="secondary" onClick={onApply} disabled={disabled}>
          Apply
        </button>
      </div>
      <fieldset>
        <legend>Sunlight</legend>
        <div className="chips">
          {metadataValues("Light Needs", LIGHT_OPTIONS).map((option) => (
            <button
              key={option}
              type="button"
              className={filters.light.includes(option) ? "chip active" : "chip"}
              onClick={() => toggleValue("light", option)}
            >
              {option}
            </button>
          ))}
        </div>
      </fieldset>
      <fieldset>
        <legend>Water</legend>
        <div className="chips">
          {metadataValues("Water Amount", WATER_OPTIONS).map((option) => (
            <button
              key={option}
              type="button"
              className={filters.water.includes(option) ? "chip active" : "chip"}
              onClick={() => toggleValue("water", option)}
            >
              {option}
            </button>
          ))}
        </div>
      </fieldset>
      <fieldset>
        <legend>Flammability</legend>
        <div className="chips">
          {metadataValues("Flammability", FLAMMABILITY_OPTIONS).map((option) => (
            <button
              key={option}
              type="button"
              className={filters.flammability.includes(option) ? "chip active" : "chip"}
              onClick={() => toggleValue("flammability", option)}
            >
              {option}
            </button>
          ))}
        </div>
      </fieldset>
      <label className="toggle">
        <input
          type="checkbox"
          checked={filters.deer_resistance}
          onChange={(event) => onChange({ ...filters, deer_resistance: event.target.checked })}
        />
        Deer resistance required
      </label>
    </section>
  );
}
