export type SiteFilters = {
  light: string[];
  water: string[];
  flammability: string[];
  deer_resistance: boolean;
};

export type GeometryGeoJson = {
  type: string;
  coordinates: number[][][] | number[][][][];
};

export type CanvasGeometry = {
  type: string;
  paths: string[];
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
    geometry_geojson?: GeometryGeoJson | null;
    canvas_geometry?: CanvasGeometry | null;
    secondary_geometry_geojson: GeometryGeoJson[];
    secondary_canvas_geometry: CanvasGeometry[];
    feet_to_pixels?: number | null;
  };
  raw_footprint: {
    building_found: boolean;
    properties?: Record<string, unknown>;
    geometry_geojson?: GeometryGeoJson | null;
    secondary_geometry_geojson: GeometryGeoJson[];
  };
  diagram: {
    width: number;
    height: number;
    padding: number;
  };
  plants: Plant[];
  raw_plants: Record<string, unknown>;
  disclaimers: string[];
};

export type FilterMetadata = {
  name: string;
  id?: string;
  selectionType?: string;
  valueType?: string;
  valuesAllowed: string[];
};
