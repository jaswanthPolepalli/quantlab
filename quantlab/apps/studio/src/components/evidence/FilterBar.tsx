"use client";

import { useState, useRef, useEffect } from "react";
import { Search, X, ChevronDown, SlidersHorizontal, Filter } from "lucide-react";
import { Button } from "@/components/design-system/Button";
import { Badge } from "@/components/design-system/Badge";
import { cn } from "@/lib/utils";
import type { EvidenceFilters, EvidenceType } from "@/types/evidence";
import type { ValidationStatus } from "@/types";

interface FilterBarProps {
  filters: EvidenceFilters;
  onChange: (f: Partial<EvidenceFilters>) => void;
  onReset: () => void;
  researchPrograms: string[];
  tags: string[];
  researchers: Array<{ id: string; name: string }>;
  datasets: Array<{ id: string; name: string }>;
  activeCount?: number;
  className?: string;
}

const EVIDENCE_TYPES: EvidenceType[] = ["statistical", "quantitative", "computational", "observational", "qualitative"];
const VALIDATION_STATUSES: ValidationStatus[] = ["passed", "conditionally_passed", "in_review", "pending", "failed"];

export function FilterBar({
  filters,
  onChange,
  onReset,
  researchPrograms,
  tags,
  researchers,
  datasets,
  activeCount = 0,
  className,
}: FilterBarProps) {
  const [showAdvanced, setShowAdvanced] = useState(false);
  const searchRef = useRef<HTMLInputElement>(null);

  // ── Keyboard shortcut: / to focus search ─────────────────────────────────
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === "/" && document.activeElement?.tagName !== "INPUT" && document.activeElement?.tagName !== "TEXTAREA") {
        e.preventDefault();
        searchRef.current?.focus();
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  function toggleMulti<T extends string>(arr: T[], value: T): T[] {
    return arr.includes(value) ? arr.filter((v) => v !== value) : [...arr, value];
  }

  return (
    <div className={cn("space-y-3", className)}>
      {/* Search + toggle row */}
      <div className="flex items-center gap-2">
        {/* Search input */}
        <div className="relative flex-1">
          <Search
            size={14}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--color-text-disabled)]"
          />
          <input
            ref={searchRef}
            type="search"
            value={filters.search}
            onChange={(e) => onChange({ search: e.target.value })}
            placeholder="Search evidence… (press / to focus)"
            aria-label="Search evidence"
            className={cn(
              "w-full h-9 pl-9 pr-4 rounded-[var(--radius-md)] text-sm",
              "bg-[var(--color-surface-2)] border border-[var(--color-border)]",
              "text-[var(--color-text-primary)] placeholder:text-[var(--color-text-disabled)]",
              "focus:outline-none focus:ring-2 focus:ring-[var(--color-brand-400)] focus:border-transparent",
              "transition-all"
            )}
          />
          {filters.search && (
            <button
              onClick={() => onChange({ search: "" })}
              className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[var(--color-text-disabled)] hover:text-[var(--color-text-secondary)]"
              aria-label="Clear search"
            >
              <X size={13} />
            </button>
          )}
        </div>

        {/* Advanced toggle */}
        <Button
          variant={showAdvanced ? "secondary" : "ghost"}
          size="md"
          onClick={() => setShowAdvanced(!showAdvanced)}
          aria-expanded={showAdvanced}
          aria-controls="filter-advanced"
          className="shrink-0"
        >
          <SlidersHorizontal size={14} />
          Filters
          {activeCount > 0 && (
            <span className="ml-1 h-4 w-4 rounded-full bg-[var(--color-brand-500)] text-white text-[10px] flex items-center justify-center">
              {activeCount}
            </span>
          )}
          <ChevronDown size={12} className={cn("transition-transform", showAdvanced && "rotate-180")} />
        </Button>

        {activeCount > 0 && (
          <Button variant="ghost" size="md" onClick={onReset} className="shrink-0 text-[var(--color-error)]">
            <X size={13} />
            Reset
          </Button>
        )}
      </div>

      {/* Quick filter pills */}
      <div className="flex items-center gap-2 flex-wrap" role="group" aria-label="Quick filters">
        <Filter size={12} className="text-[var(--color-text-disabled)] shrink-0" />
        {EVIDENCE_TYPES.map((t) => (
          <button
            key={t}
            onClick={() => onChange({ types: toggleMulti(filters.types, t) })}
            aria-pressed={filters.types.includes(t)}
            className={cn(
              "px-2.5 py-1 rounded-full text-[10px] font-medium border transition-all",
              filters.types.includes(t)
                ? "bg-[var(--color-brand-500)]/20 border-[var(--color-brand-500)]/50 text-[var(--color-brand-300)]"
                : "bg-transparent border-[var(--color-border)] text-[var(--color-text-tertiary)] hover:border-[var(--color-brand-500)]/30"
            )}
          >
            {t}
          </button>
        ))}
        <div className="h-3 w-px bg-[var(--color-border)] mx-1" />
        {VALIDATION_STATUSES.map((s) => (
          <button
            key={s}
            onClick={() => onChange({ validationStatuses: toggleMulti(filters.validationStatuses, s) })}
            aria-pressed={filters.validationStatuses.includes(s)}
            className={cn(
              "px-2.5 py-1 rounded-full text-[10px] font-medium border transition-all",
              filters.validationStatuses.includes(s)
                ? "bg-[var(--color-success)]/20 border-[var(--color-success)]/40 text-[var(--color-success)]"
                : "bg-transparent border-[var(--color-border)] text-[var(--color-text-tertiary)] hover:border-[var(--color-success)]/30"
            )}
          >
            {s.replace("_", " ")}
          </button>
        ))}
      </div>

      {/* Advanced panel */}
      {showAdvanced && (
        <div
          id="filter-advanced"
          className="rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-1)] p-4 space-y-4"
        >
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Research Programs */}
            <FilterSelect
              label="Research Program"
              options={researchPrograms.map((r) => ({ value: r, label: r.replace(/-/g, " ").replace(/RP \d+ /i, "") }))}
              selected={filters.researchPrograms}
              onChange={(v) => onChange({ researchPrograms: v })}
            />
            {/* Datasets */}
            <FilterSelect
              label="Dataset"
              options={datasets.map((d) => ({ value: d.id, label: d.name }))}
              selected={filters.datasets}
              onChange={(v) => onChange({ datasets: v })}
            />
            {/* Researchers */}
            <FilterSelect
              label="Researcher"
              options={researchers.map((r) => ({ value: r.id, label: r.name }))}
              selected={filters.researchers}
              onChange={(v) => onChange({ researchers: v })}
            />
          </div>

          {/* Confidence range */}
          <div className="space-y-2">
            <label className="text-xs font-medium text-[var(--color-text-secondary)]">
              Confidence Range:{" "}
              <span className="font-mono text-[var(--color-text-primary)]">
                {Math.round(filters.confidenceMin * 100)}% – {Math.round(filters.confidenceMax * 100)}%
              </span>
            </label>
            <div className="flex items-center gap-3">
              <input
                type="range"
                min={0}
                max={100}
                value={Math.round(filters.confidenceMin * 100)}
                onChange={(e) => onChange({ confidenceMin: parseInt(e.target.value) / 100 })}
                className="flex-1 accent-[var(--color-brand-500)]"
                aria-label="Minimum confidence"
              />
              <input
                type="range"
                min={0}
                max={100}
                value={Math.round(filters.confidenceMax * 100)}
                onChange={(e) => onChange({ confidenceMax: parseInt(e.target.value) / 100 })}
                className="flex-1 accent-[var(--color-brand-500)]"
                aria-label="Maximum confidence"
              />
            </div>
          </div>

          {/* Date range */}
          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-1">
              <label className="text-xs text-[var(--color-text-secondary)]">From Date</label>
              <input
                type="date"
                value={filters.dateFrom}
                onChange={(e) => onChange({ dateFrom: e.target.value })}
                className={cn(
                  "w-full h-8 px-3 rounded-[var(--radius-md)] text-xs",
                  "bg-[var(--color-surface-2)] border border-[var(--color-border)]",
                  "text-[var(--color-text-primary)]",
                  "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                )}
                aria-label="Filter from date"
              />
            </div>
            <div className="space-y-1">
              <label className="text-xs text-[var(--color-text-secondary)]">To Date</label>
              <input
                type="date"
                value={filters.dateTo}
                onChange={(e) => onChange({ dateTo: e.target.value })}
                className={cn(
                  "w-full h-8 px-3 rounded-[var(--radius-md)] text-xs",
                  "bg-[var(--color-surface-2)] border border-[var(--color-border)]",
                  "text-[var(--color-text-primary)]",
                  "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                )}
                aria-label="Filter to date"
              />
            </div>
          </div>

          {/* Tags */}
          <div className="space-y-2">
            <label className="text-xs font-medium text-[var(--color-text-secondary)]">Tags</label>
            <div className="flex flex-wrap gap-1.5 max-h-20 overflow-y-auto">
              {tags.slice(0, 40).map((tag) => (
                <button
                  key={tag}
                  onClick={() => onChange({ tags: toggleMulti(filters.tags, tag) })}
                  aria-pressed={filters.tags.includes(tag)}
                  className={cn(
                    "px-2 py-0.5 rounded text-[10px] border transition-all",
                    filters.tags.includes(tag)
                      ? "bg-[var(--color-brand-500)]/20 border-[var(--color-brand-500)]/40 text-[var(--color-brand-300)]"
                      : "border-[var(--color-border)] text-[var(--color-text-disabled)] hover:border-[var(--color-brand-500)]/30"
                  )}
                >
                  {tag}
                </button>
              ))}
            </div>
          </div>

          {/* Active filters summary */}
          {activeCount > 0 && (
            <div className="flex items-center justify-between pt-2 border-t border-[var(--color-border-subtle)]">
              <span className="text-xs text-[var(--color-text-tertiary)]">
                {activeCount} active filter{activeCount !== 1 ? "s" : ""}
              </span>
              <Button variant="ghost" size="sm" onClick={onReset} className="text-[var(--color-error)] h-7">
                <X size={12} />
                Clear all
              </Button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ── Reusable multi-select ─────────────────────────────────────────────────────

function FilterSelect({
  label,
  options,
  selected,
  onChange,
}: {
  label: string;
  options: Array<{ value: string; label: string }>;
  selected: string[];
  onChange: (v: string[]) => void;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  return (
    <div ref={ref} className="relative space-y-1">
      <label className="text-xs text-[var(--color-text-secondary)]">{label}</label>
      <button
        onClick={() => setOpen(!open)}
        aria-expanded={open}
        className={cn(
          "w-full h-8 px-3 rounded-[var(--radius-md)] text-xs text-left flex items-center justify-between",
          "bg-[var(--color-surface-2)] border border-[var(--color-border)]",
          "text-[var(--color-text-primary)]",
          "hover:border-[var(--color-brand-400)] focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]",
          "transition-all"
        )}
      >
        <span className={selected.length === 0 ? "text-[var(--color-text-disabled)]" : ""}>
          {selected.length === 0 ? `All ${label}s` : `${selected.length} selected`}
        </span>
        <ChevronDown size={12} className={cn("text-[var(--color-text-disabled)] transition-transform", open && "rotate-180")} />
      </button>

      {open && (
        <div className="absolute top-full mt-1 left-0 right-0 z-50 rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)] shadow-[var(--shadow-panel)] max-h-48 overflow-y-auto">
          {options.map((opt) => (
            <label
              key={opt.value}
              className={cn(
                "flex items-center gap-2 px-3 py-2 text-xs cursor-pointer hover:bg-[var(--color-surface-3)] transition-colors"
              )}
            >
              <input
                type="checkbox"
                checked={selected.includes(opt.value)}
                onChange={() => {
                  const next = selected.includes(opt.value)
                    ? selected.filter((v) => v !== opt.value)
                    : [...selected, opt.value];
                  onChange(next);
                }}
                className="accent-[var(--color-brand-500)]"
              />
              <span className="text-[var(--color-text-primary)] truncate">{opt.label}</span>
            </label>
          ))}
          {options.length === 0 && (
            <div className="px-3 py-4 text-xs text-[var(--color-text-disabled)] text-center">
              No options available
            </div>
          )}
        </div>
      )}
    </div>
  );
}
