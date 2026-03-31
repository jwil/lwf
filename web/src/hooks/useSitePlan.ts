import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { generateSitePlan, getFilterMetadata } from "../lib/api";
import type { FilterMetadata, Plant, SiteFilters, SitePlanResponse } from "../lib/types";

const defaultFilters: SiteFilters = {
  light: ["Full Sun"],
  water: ["Low"],
  flammability: [],
  deer_resistance: true,
};

export function useSitePlan() {
  const [address, setAddress] = useState("");
  const [filters, setFilters] = useState<SiteFilters>(defaultFilters);
  const [data, setData] = useState<SitePlanResponse | null>(null);
  const [selectedPlantId, setSelectedPlantId] = useState<string | null>(null);
  const [status, setStatus] = useState("Idle");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [rawData, setRawData] = useState("No data retrieved yet.");
  const filterMetadataQuery = useQuery({
    queryKey: ["filter-metadata"],
    queryFn: getFilterMetadata,
    staleTime: 1000 * 60 * 60,
  });

  const mutation = useMutation({
    mutationFn: async ({
      nextAddress,
      nextFilters,
      includePlants,
    }: {
      nextAddress: string;
      nextFilters: SiteFilters;
      includePlants: boolean;
    }) => generateSitePlan(nextAddress, nextFilters, includePlants),
    onMutate: ({ includePlants }) => {
      setErrorMessage(null);
      setRawData("");
      setStatus(includePlants ? "Suggesting plants..." : "Searching...");
      if (includePlants) {
        setData((current) => (current ? { ...current, plants: [], disclaimers: current.disclaimers } : current));
      } else {
        setData(null);
      }
      setSelectedPlantId(null);
    },
    onSuccess: (response) => {
      setData(response);
      setSelectedPlantId(response.plants[0]?.id ?? null);
      const debugPayload = {
        ...response,
        debug_summary: {
          overture_properties: response.raw_footprint.properties ?? {},
          plant_search_count: Array.isArray((response.raw_plants as { detail_responses?: unknown[] }).detail_responses)
            ? (response.raw_plants as { detail_responses: unknown[] }).detail_responses.length
            : 0,
        },
      };
      setRawData(JSON.stringify(debugPayload, null, 2));
      setStatus("Complete");
    },
    onError: (error) => {
      const message = error instanceof Error ? error.message : "Unknown request failure";
      setStatus(`Error: ${message}`);
      setErrorMessage(message);
      setRawData(message);
    },
  });

  return {
    address,
    filters,
    isLoading: mutation.isPending,
    isFindingProperty: mutation.isPending && mutation.variables?.includePlants === false,
    isSuggestingPlants: mutation.isPending && mutation.variables?.includePlants === true,
    status,
    plants: data?.plants ?? [],
    diagram: data,
    rawData,
    filterMetadata: filterMetadataQuery.data ?? ([] as FilterMetadata[]),
    errorMessage,
    selectedPlantId,
    findProperty: (nextAddress: string) => {
      setAddress(nextAddress);
      mutation.mutate({ nextAddress, nextFilters: filters, includePlants: false });
    },
    suggestPlants: () => {
      if (!address) {
        return;
      }
      mutation.mutate({ nextAddress: address, nextFilters: filters, includePlants: true });
    },
    updateFilters: (nextFilters: SiteFilters) => setFilters(nextFilters),
    selectPlant: (plantId: string) => setSelectedPlantId(plantId),
    movePlant: (plantId: string, x: number, y: number) => {
      setData((current) => {
        if (!current) {
          return current;
        }
        const plants = current.plants.map((plant: Plant) =>
          plant.id === plantId && plant.placement
            ? {
                ...plant,
                placement: {
                  ...plant.placement,
                  x,
                  y,
                  autoPlaced: false,
                },
              }
            : plant,
        );
        return { ...current, plants };
      });
    },
    clearError: () => setErrorMessage(null),
  };
}
