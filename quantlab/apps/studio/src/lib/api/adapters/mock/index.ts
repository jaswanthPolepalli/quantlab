/**
 * Mock Adapter Index
 *
 * Re-exports every mock adapter as a named export AND assembles the
 * combined `AdapterModule` used by the adapter registry.
 * All adapters delegate to the existing mock service layer to keep
 * a single source of mock data.
 */

export { experimentsAdapter as experiments } from "./experiments";
export { evidenceAdapter as evidence } from "./evidence";
export { knowledgeAdapter as knowledge } from "./knowledge";
export { validationAdapter as validation } from "./validation";
export { datasetsAdapter as datasets } from "./datasets";
export { reportsAdapter as reports } from "./reports";
export { dashboardAdapter as dashboard } from "./dashboard";
export { notificationsAdapter as notifications } from "./notifications";
export { evidenceExplorerAdapter as evidenceExplorer } from "./evidenceExplorer";
export { knowledgeExplorerAdapter as knowledgeExplorer } from "./knowledgeExplorer";
export { researchAdapter as research } from "./research";

/** No-op ping – mock is always "reachable" */
export async function ping(): Promise<void> {
  return;
}
