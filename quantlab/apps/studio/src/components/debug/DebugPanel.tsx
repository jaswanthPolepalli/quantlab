/**
 * DebugPanel – Development-only observability panel
 *
 * Displays:
 *  - Active data source mode (MOCK / BACKEND / AUTO)
 *  - Recent request timings
 *  - Average response time
 *  - Feature flag overview
 *
 * Rendered only when NODE_ENV === "development".
 * Triggered by pressing Shift+D anywhere in the app.
 */
"use client";

import React, { useState, useEffect } from "react";
import { timingStore } from "@/lib/api/logger";
import { getDataSourceMode, isLiveBackend } from "@/lib/api/env";
import type { RequestTiming } from "@/lib/api/types";

function useTimings() {
  const [timings, setTimings] = useState<readonly RequestTiming[]>([]);

  useEffect(() => {
    setTimings(timingStore.getLast(20));
    const id = setInterval(() => {
      setTimings(timingStore.getLast(20));
    }, 1000);
    return () => clearInterval(id);
  }, []);

  return timings;
}

export function DebugPanel() {
  const [open, setOpen] = useState(false);
  const timings = useTimings();

  // Keyboard shortcut: Shift+D
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.shiftKey && e.key === "D") {
        setOpen((o) => !o);
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  if (process.env["NODE_ENV"] !== "development") return null;
  if (!open) {
    return (
      <button
        onClick={() => setOpen(true)}
        className="fixed bottom-4 right-4 z-50 rounded-full bg-violet-600 px-3 py-1.5 text-xs font-mono text-white shadow-lg opacity-70 hover:opacity-100"
        title="Open API Debug Panel (Shift+D)"
      >
        DEBUG
      </button>
    );
  }

  const mode = getDataSourceMode();
  const live = isLiveBackend();
  const avg = timingStore.averageDurationMs;

  return (
    <div className="fixed bottom-4 right-4 z-50 w-[520px] max-h-[600px] overflow-auto rounded-xl border border-violet-700 bg-zinc-900 text-xs text-zinc-200 shadow-2xl font-mono">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-violet-700/50 bg-violet-950 px-4 py-2">
        <span className="font-semibold text-violet-300">QuantLab API Debug Panel</span>
        <div className="flex items-center gap-2">
          <span
            className={`rounded px-2 py-0.5 text-[10px] font-bold uppercase ${
              live
                ? "bg-emerald-600 text-white"
                : "bg-amber-600 text-white"
            }`}
          >
            {mode}
          </span>
          <button
            onClick={() => setOpen(false)}
            className="rounded px-1.5 py-0.5 hover:bg-zinc-700 text-zinc-400 hover:text-zinc-100"
          >
            ✕
          </button>
        </div>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-3 divide-x divide-zinc-700 border-b border-zinc-700">
        <div className="px-4 py-2">
          <div className="text-zinc-500 mb-0.5">Requests</div>
          <div className="text-lg font-bold text-violet-300">{timings.length}</div>
        </div>
        <div className="px-4 py-2">
          <div className="text-zinc-500 mb-0.5">Avg (ms)</div>
          <div className="text-lg font-bold text-violet-300">{avg}</div>
        </div>
        <div className="px-4 py-2">
          <div className="text-zinc-500 mb-0.5">Errors</div>
          <div className="text-lg font-bold text-red-400">
            {timings.filter((t) => typeof t.status === "number" && t.status >= 400).length}
          </div>
        </div>
      </div>

      {/* Request log */}
      <div className="divide-y divide-zinc-800">
        {timings.length === 0 && (
          <div className="px-4 py-6 text-center text-zinc-500">No requests yet.</div>
        )}
        {timings.map((t) => (
          <div key={t.requestId} className="flex items-center gap-2 px-4 py-2 hover:bg-zinc-800">
            <span
              className={`w-8 text-center rounded px-1 text-[10px] font-bold ${
                typeof t.status === "number" && t.status >= 400
                  ? "bg-red-900 text-red-300"
                  : "bg-emerald-900 text-emerald-300"
              }`}
            >
              {t.status}
            </span>
            <span className="text-zinc-400 w-12 text-right shrink-0">{t.method}</span>
            <span className="flex-1 truncate text-zinc-200">{t.endpoint}</span>
            <span className="shrink-0 text-zinc-500">{t.durationMs}ms</span>
            {t.cached && (
              <span className="text-[10px] text-blue-400 font-bold">CACHED</span>
            )}
          </div>
        ))}
      </div>

      <div className="border-t border-zinc-700 px-4 py-2 text-zinc-600">
        Press Shift+D to hide
      </div>
    </div>
  );
}
