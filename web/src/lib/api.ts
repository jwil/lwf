import type { FilterMetadata, SiteFilters, SitePlanResponse } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api";

export async function generateSitePlan(
  address: string,
  filters: SiteFilters,
  includePlants: boolean,
): Promise<SitePlanResponse> {
  const response = await fetch(`${API_BASE}/v1/site-plan/generate`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      address: { full: address },
      filters,
      include_plants: includePlants,
    }),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Unable to generate site plan (${response.status}): ${detail || "no response body"}`);
  }

  return response.json();
}

export async function getFilterMetadata(): Promise<FilterMetadata[]> {
  const response = await fetch(`${API_BASE}/v1/plants/filters`);
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Unable to load filter metadata (${response.status}): ${detail || "no response body"}`);
  }
  return response.json();
}
