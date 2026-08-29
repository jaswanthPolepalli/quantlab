/**
 * QuantLab API Layer – Environment & Data-Source Resolution
 *
 * Reads `NEXT_PUBLIC_DATA_SOURCE` from the environment and resolves it to
 * the canonical `DataSourceMode`.  Components and hooks never read env vars
 * directly – they always call `getDataSourceMode()`.
 *
 * Valid values:
 *   MOCK    – always use mock adapters (default when env var is absent)
 *   BACKEND – always use the real HTTP backend
 *   AUTO    – use BACKEND when `NEXT_PUBLIC_API_URL` is reachable, else MOCK
 */

import type { DataSourceMode } from "./types";

let _resolvedMode: DataSourceMode | null = null;

export function getDataSourceMode(): DataSourceMode {
  if (_resolvedMode !== null) return _resolvedMode;

  const raw = (process.env["NEXT_PUBLIC_DATA_SOURCE"] ?? "MOCK")
    .trim()
    .toUpperCase() as DataSourceMode;

  if (raw === "MOCK" || raw === "BACKEND" || raw === "AUTO") {
    _resolvedMode = raw;
  } else {
    console.warn(
      `[QuantLab] Unknown NEXT_PUBLIC_DATA_SOURCE="${raw}". Falling back to MOCK.`
    );
    _resolvedMode = "MOCK";
  }

  return _resolvedMode;
}

/** Override during tests */
export function setDataSourceMode(mode: DataSourceMode): void {
  _resolvedMode = mode;
}

export function resetDataSourceMode(): void {
  _resolvedMode = null;
}

/**
 * Returns true when the current runtime is definitively running against
 * the real backend.  Used by the debug panel to display a badge.
 */
export function isLiveBackend(): boolean {
  return getDataSourceMode() === "BACKEND";
}
