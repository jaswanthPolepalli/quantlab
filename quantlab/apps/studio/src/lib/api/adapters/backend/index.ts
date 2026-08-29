/**
 * Backend Adapter Index
 *
 * Assembles the real-HTTP adapter module.  Each domain adapter is a thin
 * wrapper over the shared `ApiClient`, translating backend JSON payloads into
 * the same shapes the mock adapters produce.
 *
 * CONTRACT NOTE: The Python backend is expected to expose endpoints documented
 * in `src/lib/api/backend/` contract files.  Until the backend is reachable,
 * importing this module while `NEXT_PUBLIC_DATA_SOURCE=BACKEND` will produce
 * real HTTP requests that fail gracefully via the retry + error normalisation
 * layer.
 */

export { experimentsBackendAdapter as experiments } from "./experiments";
export { evidenceBackendAdapter as evidence } from "./evidence";
export { knowledgeBackendAdapter as knowledge } from "./knowledge";
export { validationBackendAdapter as validation } from "./validation";
export { datasetsBackendAdapter as datasets } from "./datasets";
export { reportsBackendAdapter as reports } from "./reports";
export { dashboardBackendAdapter as dashboard } from "./dashboard";
export { notificationsBackendAdapter as notifications } from "./notifications";
export { evidenceExplorerBackendAdapter as evidenceExplorer } from "./evidenceExplorer";
export { knowledgeExplorerBackendAdapter as knowledgeExplorer } from "./knowledgeExplorer";
export { researchBackendAdapter as research } from "./research";

/** Lightweight health-check to determine backend reachability (used by AUTO mode) */
export async function ping(): Promise<void> {
  const { getApiClient } = await import("../../client");
  await getApiClient().get("/api/v1/health");
}
