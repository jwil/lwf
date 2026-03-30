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
  const filterMetadataQuery = useQuery({
    queryKey: ["filter-metadata"],
    queryFn: getFilterMetadata,
    staleTime: 1000 * 60 * 60,
  });

  const mutation = useMutation({
    mutationFn: async ({ nextAddress, nextFilters }: { nextAddress: string; nextFilters: SiteFilters }) =>
      generateSitePlan(nextAddress, nextFilters),
    onMutate: () => {
      setData(null);
      setSelectedPlantId(null);
      setErrorMessage(null);
      setStatus("Searching...");
    },
    onSuccess: (response) => {
      setData(response);
      setSelectedPlantId(response.plants[0]?.id ?? null);
      setStatus("Complete");
    },
    onError: (error) => {
      const message = error instanceof Error ? error.message : "Unknown request failure";
      setStatus(`Error: ${message}`);
      setErrorMessage(message);
    },
  });

  return {
    address,
    filters,
    isLoading: mutation.isPending,
    status,
    plants: data?.plants ?? [],
    diagram: data,
    rawData: status === "Searching..." ? "" : data ? JSON.stringify(data, null, 2) : "No data retrieved yet.",
    filterMetadata: filterMetadataQuery.data ?? ([] as FilterMetadata[]),
    errorMessage,
    selectedPlantId,
    generate: (nextAddress: string) => {
      setAddress(nextAddress);
      mutation.mutate({ nextAddress, nextFilters: filters });
    },
    regenerate: () => {
      if (!address) {
        return;
      }
      mutation.mutate({ nextAddress: address, nextFilters: filters });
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
