"use client";

import { useState } from "react";
import { Bookmark, BookmarkCheck, ChevronDown, Plus, Trash2 } from "lucide-react";
import { Button } from "@/components/design-system/Button";
import { cn } from "@/lib/utils";
import type { SavedView, EvidenceFilters, EvidenceSort, EvidenceViewMode } from "@/types/evidence";
import { DEFAULT_FILTERS } from "@/types/evidence";
import { formatDate } from "@/lib/utils";

const BUILT_IN_VIEWS: SavedView[] = [
  {
    id: "all",
    name: "All Evidence",
    filters: DEFAULT_FILTERS,
    sort: { field: "updatedAt", direction: "desc" },
    viewMode: "grid",
    createdAt: "2026-01-01T00:00:00Z",
    isDefault: true,
  },
  {
    id: "high-confidence",
    name: "High Confidence (≥85%)",
    filters: { ...DEFAULT_FILTERS, confidenceMin: 0.85 },
    sort: { field: "confidence", direction: "desc" },
    viewMode: "grid",
    createdAt: "2026-01-01T00:00:00Z",
  },
  {
    id: "passed",
    name: "Validation Passed",
    filters: { ...DEFAULT_FILTERS, validationStatuses: ["passed"] },
    sort: { field: "updatedAt", direction: "desc" },
    viewMode: "list",
    createdAt: "2026-01-01T00:00:00Z",
  },
  {
    id: "in-review",
    name: "Under Review",
    filters: { ...DEFAULT_FILTERS, validationStatuses: ["in_review", "pending"] },
    sort: { field: "createdAt", direction: "desc" },
    viewMode: "list",
    createdAt: "2026-01-01T00:00:00Z",
  },
  {
    id: "statistical",
    name: "Statistical Evidence",
    filters: { ...DEFAULT_FILTERS, types: ["statistical"] },
    sort: { field: "confidence", direction: "desc" },
    viewMode: "grid",
    createdAt: "2026-01-01T00:00:00Z",
  },
  {
    id: "computational",
    name: "Computational Evidence",
    filters: { ...DEFAULT_FILTERS, types: ["computational"] },
    sort: { field: "confidence", direction: "desc" },
    viewMode: "grid",
    createdAt: "2026-01-01T00:00:00Z",
  },
];

interface SavedViewSelectorProps {
  activeViewId: string;
  filters: EvidenceFilters;
  sort: EvidenceSort;
  viewMode: EvidenceViewMode;
  onSelectView: (view: SavedView) => void;
  className?: string;
}

export function SavedViewSelector({
  activeViewId,
  filters,
  sort,
  viewMode,
  onSelectView,
  className,
}: SavedViewSelectorProps) {
  const [open, setOpen] = useState(false);
  const [userViews, setUserViews] = useState<SavedView[]>([]);
  const [saveName, setSaveName] = useState("");
  const [showSaveInput, setShowSaveInput] = useState(false);

  const allViews = [...BUILT_IN_VIEWS, ...userViews];
  const activeView = allViews.find((v) => v.id === activeViewId);

  function handleSave() {
    if (!saveName.trim()) return;
    const newView: SavedView = {
      id: `user-${Date.now()}`,
      name: saveName.trim(),
      filters,
      sort,
      viewMode,
      createdAt: new Date().toISOString(),
    };
    setUserViews((prev) => [...prev, newView]);
    setSaveName("");
    setShowSaveInput(false);
  }

  function handleDelete(id: string) {
    setUserViews((prev) => prev.filter((v) => v.id !== id));
  }

  return (
    <div className={cn("relative", className)}>
      <button
        onClick={() => setOpen(!open)}
        aria-expanded={open}
        aria-haspopup="listbox"
        className={cn(
          "flex items-center gap-2 h-9 px-3 rounded-[var(--radius-md)] text-sm",
          "bg-[var(--color-surface-2)] border border-[var(--color-border)]",
          "text-[var(--color-text-primary)] hover:border-[var(--color-brand-400)]",
          "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)] transition-all"
        )}
      >
        <Bookmark size={14} className="text-[var(--color-brand-400)]" />
        <span className="text-xs max-w-[120px] truncate">{activeView?.name ?? "Select View"}</span>
        <ChevronDown size={12} className={cn("text-[var(--color-text-disabled)] transition-transform ml-1", open && "rotate-180")} />
      </button>

      {open && (
        <div className="absolute top-full mt-1 left-0 z-50 w-56 rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-2)] shadow-[var(--shadow-panel)] py-1">
          {/* Built-in views */}
          <div className="px-2 py-1">
            <span className="text-[9px] uppercase tracking-wider text-[var(--color-text-disabled)] font-medium px-2">
              System Views
            </span>
          </div>
          {BUILT_IN_VIEWS.map((view) => (
            <button
              key={view.id}
              role="option"
              aria-selected={view.id === activeViewId}
              onClick={() => { onSelectView(view); setOpen(false); }}
              className={cn(
                "w-full flex items-center justify-between px-3 py-2 text-xs hover:bg-[var(--color-surface-3)] transition-colors text-left",
                view.id === activeViewId && "text-[var(--color-brand-400)]"
              )}
            >
              <span className="flex items-center gap-2">
                {view.id === activeViewId ? (
                  <BookmarkCheck size={12} className="text-[var(--color-brand-400)]" />
                ) : (
                  <Bookmark size={12} className="text-[var(--color-text-disabled)]" />
                )}
                {view.name}
              </span>
              {view.id === activeViewId && (
                <span className="h-1.5 w-1.5 rounded-full bg-[var(--color-brand-400)]" />
              )}
            </button>
          ))}

          {/* User views */}
          {userViews.length > 0 && (
            <>
              <div className="mx-2 my-1 h-px bg-[var(--color-border-subtle)]" />
              <div className="px-2 py-1">
                <span className="text-[9px] uppercase tracking-wider text-[var(--color-text-disabled)] font-medium px-2">
                  Saved Views
                </span>
              </div>
              {userViews.map((view) => (
                <div key={view.id} className="flex items-center hover:bg-[var(--color-surface-3)]">
                  <button
                    role="option"
                    aria-selected={view.id === activeViewId}
                    onClick={() => { onSelectView(view); setOpen(false); }}
                    className="flex-1 text-left px-3 py-2 text-xs"
                  >
                    <div className="flex items-center gap-2">
                      <Bookmark size={12} className="text-[var(--color-text-disabled)]" />
                      <span>{view.name}</span>
                    </div>
                    <span className="text-[10px] text-[var(--color-text-disabled)] pl-5">
                      {formatDate(view.createdAt)}
                    </span>
                  </button>
                  <button
                    onClick={() => handleDelete(view.id)}
                    className="p-2 text-[var(--color-text-disabled)] hover:text-[var(--color-error)] transition-colors"
                    aria-label={`Delete ${view.name}`}
                  >
                    <Trash2 size={11} />
                  </button>
                </div>
              ))}
            </>
          )}

          {/* Save current view */}
          <div className="mx-2 my-1 h-px bg-[var(--color-border-subtle)]" />
          {showSaveInput ? (
            <div className="px-2 py-2 space-y-2">
              <input
                autoFocus
                type="text"
                value={saveName}
                onChange={(e) => setSaveName(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") handleSave();
                  if (e.key === "Escape") setShowSaveInput(false);
                }}
                placeholder="View name…"
                className="w-full h-7 px-2 text-xs rounded bg-[var(--color-surface-3)] border border-[var(--color-border)] text-[var(--color-text-primary)] focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
              />
              <div className="flex gap-1">
                <Button variant="primary" size="xs" onClick={handleSave} className="flex-1">Save</Button>
                <Button variant="ghost" size="xs" onClick={() => setShowSaveInput(false)} className="flex-1">Cancel</Button>
              </div>
            </div>
          ) : (
            <button
              onClick={() => setShowSaveInput(true)}
              className="w-full flex items-center gap-2 px-3 py-2 text-xs text-[var(--color-brand-400)] hover:bg-[var(--color-surface-3)] transition-colors"
            >
              <Plus size={12} />
              Save current view
            </button>
          )}
        </div>
      )}
    </div>
  );
}
