/**
 * Adapter registry – resolves the correct adapter implementation based on
 * the configured DataSourceMode.  No component should import adapters directly;
 * they call the domain-specific API modules (experiments.ts, evidence.ts, …)
 * which delegate through here.
 */

import { getDataSourceMode } from "../env";
import type {
  ExperimentsAdapter,
  EvidenceAdapter,
  KnowledgeAdapter,
  ValidationAdapter,
  DatasetsAdapter,
  ReportsAdapter,
  DashboardAdapter,
  NotificationsAdapter,
  EvidenceExplorerAdapter,
  KnowledgeExplorerAdapter,
  ResearchAdapter,
} from "./types";

// Lazy imports avoid bundling unused adapters in production builds.
// The mock adapter is tree-shaken away in BACKEND-only builds.

async function getMockAdapters() {
  return await import("./mock/index");
}

async function getBackendAdapters() {
  return await import("./backend/index");
}

async function resolveAdapters() {
  const mode = getDataSourceMode();

  if (mode === "BACKEND") return getBackendAdapters();
  if (mode === "MOCK") return getMockAdapters();

  // AUTO: attempt backend, fall back to mock
  try {
    const backend = await getBackendAdapters();
    // Lightweight health probe (backend adapters expose a `ping` helper)
    await backend.ping();
    return backend;
  } catch {
    console.info("[QuantLab] Backend unreachable – falling back to MOCK adapters.");
    return getMockAdapters();
  }
}

// ── Singleton per adapter domain ──────────────────────────────────────────────

type AdapterModule = Awaited<ReturnType<typeof getMockAdapters>>;
let _adapters: AdapterModule | null = null;

async function adapters(): Promise<AdapterModule> {
  if (!_adapters) {
    _adapters = await resolveAdapters();
  }
  return _adapters;
}

/** Reset cached adapters (useful in tests when switching modes) */
export function resetAdapterCache(): void {
  _adapters = null;
}

// ── Typed accessor helpers ────────────────────────────────────────────────────

export async function experimentsAdapter(): Promise<ExperimentsAdapter> {
  return (await adapters()).experiments;
}

export async function evidenceAdapter(): Promise<EvidenceAdapter> {
  return (await adapters()).evidence;
}

export async function knowledgeAdapter(): Promise<KnowledgeAdapter> {
  return (await adapters()).knowledge;
}

export async function validationAdapter(): Promise<ValidationAdapter> {
  return (await adapters()).validation;
}

export async function datasetsAdapter(): Promise<DatasetsAdapter> {
  return (await adapters()).datasets;
}

export async function reportsAdapter(): Promise<ReportsAdapter> {
  return (await adapters()).reports;
}

export async function dashboardAdapter(): Promise<DashboardAdapter> {
  return (await adapters()).dashboard;
}

export async function notificationsAdapter(): Promise<NotificationsAdapter> {
  return (await adapters()).notifications;
}

export async function evidenceExplorerAdapter(): Promise<EvidenceExplorerAdapter> {
  return (await adapters()).evidenceExplorer;
}

export async function knowledgeExplorerAdapter(): Promise<KnowledgeExplorerAdapter> {
  return (await adapters()).knowledgeExplorer;
}

export async function researchAdapter(): Promise<ResearchAdapter> {
  return (await adapters()).research;
}
