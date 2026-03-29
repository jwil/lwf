export type SiteFilters = {
  light: string[];
  water: string[];
  flammability: string[];
  deer_resistance: boolean;
};

export type PlantPlacement = {
  icon: string;
  x: number;
  y: number;
  autoPlaced: boolean;
  setback_feet?: number | null;
  hiz_zone?: string | null;
};

export type Plant = {
  id: string;
  common_name: string;
  scientific_name?: string | null;
  image_url?: string | null;
  risk_reduction?: string | null;
  placement?: PlantPlacement | null;
  attributes: Array<{
    name: string;
    display_value?: string | null;
    raw_value?: string | null;
  }>;
};

export type SitePlanResponse = {
  address: { full: string };
  geocode: {
    normalized_address: string;
    lat: number;
    lon: number;
    provider: string;
  };
  footprint: {
    building_found: boolean;
    footprint_area_sqft?: number | null;
    footprint_area_m2?: number | null;
    canvas_geometry?: { type: string; paths: string[] } | null;
  };
  diagram: {
    width: number;
    height: number;
    padding: number;
  };
  plants: Plant[];
  disclaimers: string[];
};

export type FilterMetadata = {
  name: string;
  id?: string;
  selectionType?: string;
  valueType?: string;
  valuesAllowed: string[];
};
