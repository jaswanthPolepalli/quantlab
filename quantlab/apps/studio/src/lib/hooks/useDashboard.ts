/**
 * TanStack Query hooks – Dashboard
 */
"use client";

import { useQuery } from "@tanstack/react-query";
import { dashboardAdapter } from "@/lib/api/adapters";

export const dashboardKeys = {
  all: ["dashboard"] as const,
  stats: () => [...dashboardKeys.all, "stats"] as const,
  researchProgress: () => [...dashboardKeys.all, "researchProgress"] as const,
  validationStatus: () => [...dashboardKeys.all, "validationStatus"] as const,
  evidenceSummary: () => [...dashboardKeys.all, "evidenceSummary"] as const,
  knowledgeGrowth: () => [...dashboardKeys.all, "knowledgeGrowth"] as const,
};

async function getStats() {
  const adapter = await dashboardAdapter();
  return adapter.getStats();
}

async function getResearchProgress() {
  const adapter = await dashboardAdapter();
  return adapter.getResearchProgress();
}

async function getValidationStatus() {
  const adapter = await dashboardAdapter();
  return adapter.getValidationStatus();
}

async function getEvidenceSummary() {
  const adapter = await dashboardAdapter();
  return adapter.getEvidenceSummary();
}

async function getKnowledgeGrowth() {
  const adapter = await dashboardAdapter();
  return adapter.getKnowledgeGrowth();
}

export function useDashboardStats() {
  return useQuery({ queryKey: dashboardKeys.stats(), queryFn: getStats });
}

export function useResearchProgress() {
  return useQuery({ queryKey: dashboardKeys.researchProgress(), queryFn: getResearchProgress });
}

export function useValidationStatus() {
  return useQuery({ queryKey: dashboardKeys.validationStatus(), queryFn: getValidationStatus });
}

export function useEvidenceSummary() {
  return useQuery({ queryKey: dashboardKeys.evidenceSummary(), queryFn: getEvidenceSummary });
}

export function useKnowledgeGrowth() {
  return useQuery({ queryKey: dashboardKeys.knowledgeGrowth(), queryFn: getKnowledgeGrowth });
}
