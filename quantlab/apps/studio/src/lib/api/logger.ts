/**
 * QuantLab API Layer – Logger / Observability
 *
 * Structured request logger that:
 *  - Is a no-op in production by default
 *  - Emits structured entries to the browser console (dev)
 *  - Stores performance timings in memory for the debug panel
 *  - Exposes a timing store for the optional DebugPanel component
 */

import type { RequestTiming } from "./types";

// ── Timing store ──────────────────────────────────────────────────────────────

const MAX_TIMING_ENTRIES = 200;

class TimingStore {
  private entries: RequestTiming[] = [];

  add(timing: RequestTiming): void {
    this.entries.unshift(timing);
    if (this.entries.length > MAX_TIMING_ENTRIES) {
      this.entries.length = MAX_TIMING_ENTRIES;
    }
  }

  getAll(): readonly RequestTiming[] {
    return this.entries;
  }

  getLast(n = 20): readonly RequestTiming[] {
    return this.entries.slice(0, n);
  }

  clear(): void {
    this.entries = [];
  }

  get averageDurationMs(): number {
    if (this.entries.length === 0) return 0;
    const sum = this.entries.reduce((s, e) => s + e.durationMs, 0);
    return Math.round(sum / this.entries.length);
  }
}

export const timingStore = new TimingStore();

// ── Log sink ──────────────────────────────────────────────────────────────────

const isDev = process.env["NODE_ENV"] === "development";

interface LogExtra {
  requestId?: string;
  params?: unknown;
  code?: string;
  [key: string]: unknown;
}

export const logger = {
  info(message: string, extra?: LogExtra): void {
    if (!isDev) return;
    console.info(`[QuantLab API] ${message}`, extra ?? "");
  },

  warn(message: string, extra?: LogExtra): void {
    if (!isDev) return;
    console.warn(`[QuantLab API] ${message}`, extra ?? "");
  },

  error(message: string, extra?: LogExtra): void {
    // Errors are always logged regardless of environment
    console.error(`[QuantLab API] ${message}`, extra ?? "");
  },

  timing(timing: RequestTiming): void {
    timingStore.add(timing);
    if (!isDev) return;
    const status =
      typeof timing.status === "number" ? timing.status : timing.status;
    const badge =
      typeof timing.status === "number" && timing.status >= 400 ? "⚠" : "✓";
    console.info(
      `[QuantLab API] ${badge} ${timing.method} ${timing.endpoint} ${status} (${timing.durationMs}ms)`,
      { requestId: timing.requestId, cached: timing.cached }
    );
  },
};
