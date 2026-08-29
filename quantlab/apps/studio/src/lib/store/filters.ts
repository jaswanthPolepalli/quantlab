import { create } from "zustand";
import type { ExperimentStatus } from "@/types";

interface FiltersState {
  experiments: {
    status: ExperimentStatus | "all";
    researcher: string | null;
    tags: string[];
    search: string;
  };
  setExperimentFilter: <K extends keyof FiltersState["experiments"]>(
    key: K,
    value: FiltersState["experiments"][K]
  ) => void;
  resetExperimentFilters: () => void;
}

const DEFAULT_EXPERIMENT_FILTERS: FiltersState["experiments"] = {
  status: "all",
  researcher: null,
  tags: [],
  search: "",
};

export const useFiltersStore = create<FiltersState>()((set) => ({
  experiments: { ...DEFAULT_EXPERIMENT_FILTERS },
  setExperimentFilter: (key, value) =>
    set((s) => ({
      experiments: { ...s.experiments, [key]: value },
    })),
  resetExperimentFilters: () =>
    set({ experiments: { ...DEFAULT_EXPERIMENT_FILTERS } }),
}));
