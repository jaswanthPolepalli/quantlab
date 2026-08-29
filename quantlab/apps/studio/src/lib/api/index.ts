/**
 * QuantLab API Layer – Public Barrel
 *
 * Components import from "@/lib/api" only.
 * Never import from adapter subpaths directly.
 */

// Domain functions
export * from "./experiments";
export * from "./evidence";
export * from "./knowledge";
export * from "./validation";
export * from "./datasets";
export * from "./reports";

// Types
export type { ApiError, PaginatedResponse, DataSourceMode, AuthContext, AuthProvider, FeatureFlags } from "./types";
export { QuantLabApiError } from "./errors";
export { getDataSourceMode, isLiveBackend } from "./env";
export { getApiClient, setApiClient, resetApiClient } from "./client";
export { timingStore } from "./logger";
