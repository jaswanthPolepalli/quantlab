/**
 * TanStack Query hooks – Experiments
 * Components import these hooks; no component calls services directly.
 */
"use client";

import { useQuery } from "@tanstack/react-query";
import {
  listExperiments,
  getExperimentById,
  getRecentExperiments,
} from "@/lib/api/experiments";

export const experimentKeys = {
  all: ["experiments"] as const,
  lists: () => [...experimentKeys.all, "list"] as const,
  list: (page: number, pageSize: number) =>
    [...experimentKeys.lists(), { page, pageSize }] as const,
  details: () => [...experimentKeys.all, "detail"] as const,
  detail: (id: string) => [...experimentKeys.details(), id] as const,
  recent: (limit: number) => [...experimentKeys.all, "recent", limit] as const,
};

export function useExperiments(page = 1, pageSize = 20) {
  return useQuery({
    queryKey: experimentKeys.list(page, pageSize),
    queryFn: () => listExperiments(page, pageSize),
  });
}

export function useExperiment(id: string) {
  return useQuery({
    queryKey: experimentKeys.detail(id),
    queryFn: () => getExperimentById(id),
    enabled: Boolean(id),
  });
}

export function useRecentExperiments(limit = 5) {
  return useQuery({
    queryKey: experimentKeys.recent(limit),
    queryFn: () => getRecentExperiments(limit),
  });
}
