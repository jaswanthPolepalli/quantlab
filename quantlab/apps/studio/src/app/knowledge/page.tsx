"use client";

import { useState, useCallback, useMemo, useRef } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  Search, Filter, LayoutGrid, Table2, BookOpen, X, ChevronDown, SlidersHorizontal,
  Star, StarOff, TrendingUp,
} from "lucide-react";
import Link from "next/link";

import { knowledgeExplorerService, researchProgramService, savedViewService, hypothesisService } from "@/lib/mock/services.knowledge";
import { cn } from "@/lib/utils";
import { Button } from "@/components/design-system/Button";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { SkeletonCard } from "@/components/design-system/Skeleton";
import { EmptyState, ErrorState } from "@/components/design-system/EmptyState";
import { KnowledgeCard } from "@/components/knowledge/KnowledgeCard";
import { KnowledgeTable } from "@/components/knowledge/KnowledgeTable";
import { KnowledgeMetrics } from "@/components/knowledge/KnowledgeMetrics";
import { KnowledgeSummaryPanel } from "@/components/knowledge/KnowledgeSummaryPanel";
import { ResearchProgramBadge } from "@/components/knowledge/ResearchProgramBadge";
import type { KnowledgeFilters, KnowledgeEntity } from "@/types/knowledge";

const DEFAULT_FILTERS: KnowledgeFilters = {
  query: "",
  status: "all",
  researchProgramId: "all",
  confidenceMin: 0,
  confidenceMax: 1,
  tags: [],
  researcherId: "all",
  dateFrom: "",
  dateTo: "",
  sortBy: "confidence",
  sortOrder: "desc",
  view: "grid",
};

const STATUS_OPTIONS = [
  { value: "all", label: "All Statuses" },
  { value: "established", label: "Established" },
  { value: "theory", label: "Theory" },
  { value: "hypothesis", label: "Hypothesis" },
  { value: "refuted", label: "Refuted" },
] as const;

const SORT_OPTIONS = [
  { value: "confidence", label: "Confidence" },
  { value: "updatedAt", label: "Last Updated" },
  { value: "citations", label: "Citations" },
  { value: "title", label: "Title" },
] as const;

export default function KnowledgeLibraryPage() {
  const [filters, setFilters] = useState<KnowledgeFilters>(DEFAULT_FILTERS);
  const [page, setPage] = useState(1);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showFilters, setShowFilters] = useState(false);
  const PAGE_SIZE = 20;

  const updateFilter = useCallback(<K extends keyof KnowledgeFilters>(key: K, value: KnowledgeFilters[K]) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
    setPage(1);
    if (key !== "view") setSelectedId(null);
  }, []);

  // ── Data fetching ──────────────────────────────────────────────────────────

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["knowledge-explorer", filters, page],
    queryFn: () => knowledgeExplorerService.list(filters, page, PAGE_SIZE),
  });

  const { data: stats } = useQuery({
    queryKey: ["knowledge-stats"],
    queryFn: () => knowledgeExplorerService.getSummaryStats(),
    staleTime: 60_000,
  });

  const { data: programs = [] } = useQuery({
    queryKey: ["research-programs"],
    queryFn: () => researchProgramService.list(),
    staleTime: 60_000,
  });

  const { data: savedViews = [] } = useQuery({
    queryKey: ["saved-views"],
    queryFn: () => savedViewService.list(),
    staleTime: 60_000,
  });

  const { data: tagsData = [] } = useQuery({
    queryKey: ["knowledge-tags"],
    queryFn: () => knowledgeExplorerService.getAllTags(),
    staleTime: 120_000,
  });

  const programMap = useMemo(
    () => Object.fromEntries(programs.map((p) => [p.id, p])),
    [programs]
  );

  const selectedKnowledge = useMemo(
    () => data?.data.find((k) => k.id === selectedId) ?? null,
    [data, selectedId]
  );

  const { data: selectedHypotheses } = useQuery({
    queryKey: ["knowledge-hypotheses", selectedId],
    queryFn: () => selectedId ? hypothesisService.getByKnowledge(selectedId) : Promise.resolve([]),
    enabled: !!selectedId,
  });

  const activeFilterCount = [
    filters.status !== "all" && 1,
    filters.researchProgramId !== "all" && 1,
    (filters.confidenceMin > 0 || filters.confidenceMax < 1) && 1,
    filters.tags.length > 0 && 1,
    filters.query && 1,
  ].filter(Boolean).length;

  const handleSort = useCallback((col: KnowledgeFilters["sortBy"]) => {
    if (filters.sortBy === col) {
      updateFilter("sortOrder", filters.sortOrder === "asc" ? "desc" : "asc");
    } else {
      setFilters((prev) => ({ ...prev, sortBy: col, sortOrder: "desc" }));
    }
  }, [filters.sortBy, filters.sortOrder, updateFilter]);

  const applyView = useCallback((view: typeof savedViews[0]) => {
    setFilters((prev) => ({ ...prev, ...view.filters }));
    setPage(1);
    setSelectedId(null);
  }, []);

  return (
    <div className="flex h-full min-h-0 overflow-hidden">
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* ── Header ── */}
        <div className="border-b border-[var(--color-border)] px-6 py-4 shrink-0">
          <div className="flex items-start justify-between gap-4 mb-4">
            <div>
              <h1 className="text-xl font-bold text-[var(--color-text-primary)] tracking-tight flex items-center gap-2">
                <BookOpen size={18} className="text-[var(--color-brand-400)]" />
                Knowledge Library
              </h1>
              <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5">
                {stats ? `${stats.total} knowledge entities · avg confidence ${(stats.avgConfidence * 100).toFixed(0)}%` : "Loading…"}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Link href="/knowledge/graph">
                <Button variant="secondary" size="sm">
                  <TrendingUp size={13} /> Graph
                </Button>
              </Link>
              <Link href="/knowledge/contradictions">
                <Button variant="secondary" size="sm">
                  Contradictions
                </Button>
              </Link>
              <Link href="/knowledge/evolution">
                <Button variant="secondary" size="sm">
                  Evolution
                </Button>
              </Link>
            </div>
          </div>

          {/* ── Metrics row ── */}
          {stats && (
            <KnowledgeMetrics
              total={stats.total}
              byStatus={stats.byStatus}
              avgConfidence={stats.avgConfidence}
              withContradictions={stats.withContradictions}
              className="mb-4"
            />
          )}

          {/* ── Saved Views ── */}
          {savedViews.length > 0 && (
            <div className="flex items-center gap-2 mb-3 overflow-x-auto pb-1" role="navigation" aria-label="Saved views">
              <span className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] shrink-0">
                Saved views:
              </span>
              {savedViews.map((v) => (
                <button
                  key={v.id}
                  onClick={() => applyView(v)}
                  className="inline-flex items-center gap-1.5 text-[11px] px-2.5 py-1 rounded-full border border-[var(--color-border)] bg-[var(--color-surface-2)] text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)] hover:border-[var(--color-brand-500)]/50 whitespace-nowrap transition-colors"
                  aria-label={`Apply saved view: ${v.name}`}
                >
                  <Star size={10} />
                  {v.name}
                </button>
              ))}
            </div>
          )}

          {/* ── Search + Filter bar ── */}
          <div className="flex items-center gap-2 flex-wrap">
            {/* Search */}
            <div className="relative flex-1 min-w-[200px]">
              <Search size={14} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-[var(--color-text-tertiary)]" />
              <input
                type="search"
                placeholder="Search by topic, tag, ID…"
                value={filters.query}
                onChange={(e) => updateFilter("query", e.target.value)}
                className={cn(
                  "w-full h-8 pl-8 pr-3 text-sm rounded-[var(--radius-md)] border border-[var(--color-border)]",
                  "bg-[var(--color-surface-2)] text-[var(--color-text-primary)] placeholder:text-[var(--color-text-disabled)]",
                  "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)] focus:border-[var(--color-brand-400)]"
                )}
                aria-label="Search knowledge"
              />
              {filters.query && (
                <button
                  onClick={() => updateFilter("query", "")}
                  className="absolute right-2 top-1/2 -translate-y-1/2 text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)]"
                  aria-label="Clear search"
                >
                  <X size={12} />
                </button>
              )}
            </div>

            {/* Status filter */}
            <div className="relative">
              <select
                value={filters.status}
                onChange={(e) => updateFilter("status", e.target.value as KnowledgeFilters["status"])}
                className={cn(
                  "h-8 pl-2.5 pr-7 text-xs rounded-[var(--radius-md)] border border-[var(--color-border)]",
                  "bg-[var(--color-surface-2)] text-[var(--color-text-primary)] appearance-none cursor-pointer",
                  "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                )}
                aria-label="Filter by status"
              >
                {STATUS_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
              <ChevronDown size={10} className="absolute right-2 top-1/2 -translate-y-1/2 text-[var(--color-text-tertiary)] pointer-events-none" />
            </div>

            {/* Program filter */}
            <div className="relative">
              <select
                value={filters.researchProgramId}
                onChange={(e) => updateFilter("researchProgramId", e.target.value)}
                className={cn(
                  "h-8 pl-2.5 pr-7 text-xs rounded-[var(--radius-md)] border border-[var(--color-border)]",
                  "bg-[var(--color-surface-2)] text-[var(--color-text-primary)] appearance-none cursor-pointer",
                  "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                )}
                aria-label="Filter by research program"
              >
                <option value="all">All Programs</option>
                {programs.map((p) => (
                  <option key={p.id} value={p.id}>{p.id}: {p.name.slice(0, 25)}</option>
                ))}
              </select>
              <ChevronDown size={10} className="absolute right-2 top-1/2 -translate-y-1/2 text-[var(--color-text-tertiary)] pointer-events-none" />
            </div>

            {/* Sort */}
            <div className="relative">
              <select
                value={filters.sortBy}
                onChange={(e) => setFilters((prev) => ({ ...prev, sortBy: e.target.value as KnowledgeFilters["sortBy"] }))}
                className={cn(
                  "h-8 pl-2.5 pr-7 text-xs rounded-[var(--radius-md)] border border-[var(--color-border)]",
                  "bg-[var(--color-surface-2)] text-[var(--color-text-primary)] appearance-none cursor-pointer",
                  "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                )}
                aria-label="Sort by"
              >
                {SORT_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>Sort: {o.label}</option>
                ))}
              </select>
              <ChevronDown size={10} className="absolute right-2 top-1/2 -translate-y-1/2 text-[var(--color-text-tertiary)] pointer-events-none" />
            </div>

            {/* Advanced filters toggle */}
            <Button
              variant={showFilters ? "primary" : "secondary"}
              size="sm"
              onClick={() => setShowFilters((v) => !v)}
              aria-expanded={showFilters}
              aria-label="Toggle advanced filters"
            >
              <SlidersHorizontal size={13} />
              Filters
              {activeFilterCount > 0 && (
                <span className="ml-1 h-4 w-4 rounded-full bg-[var(--color-brand-500)] text-[9px] font-bold text-white flex items-center justify-center">
                  {activeFilterCount}
                </span>
              )}
            </Button>

            {/* Clear filters */}
            {activeFilterCount > 0 && (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => { setFilters(DEFAULT_FILTERS); setPage(1); setSelectedId(null); }}
                aria-label="Clear all filters"
              >
                <X size={12} /> Clear
              </Button>
            )}

            {/* Spacer */}
            <div className="flex-1" />

            {/* Result count */}
            {data && (
              <span className="text-[11px] text-[var(--color-text-tertiary)]" aria-live="polite">
                {data.total} result{data.total !== 1 ? "s" : ""}
              </span>
            )}

            {/* View toggle */}
            <div className="flex items-center rounded-[var(--radius-md)] border border-[var(--color-border)] overflow-hidden" role="group" aria-label="View mode">
              <button
                onClick={() => updateFilter("view", "grid")}
                className={cn(
                  "h-7 w-7 flex items-center justify-center transition-colors",
                  filters.view === "grid"
                    ? "bg-[var(--color-brand-500)]/20 text-[var(--color-brand-300)]"
                    : "bg-[var(--color-surface-2)] text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)]"
                )}
                aria-label="Grid view"
                aria-pressed={filters.view === "grid"}
              >
                <LayoutGrid size={13} />
              </button>
              <button
                onClick={() => updateFilter("view", "table")}
                className={cn(
                  "h-7 w-7 flex items-center justify-center transition-colors border-l border-[var(--color-border)]",
                  filters.view === "table"
                    ? "bg-[var(--color-brand-500)]/20 text-[var(--color-brand-300)]"
                    : "bg-[var(--color-surface-2)] text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)]"
                )}
                aria-label="Table view"
                aria-pressed={filters.view === "table"}
              >
                <Table2 size={13} />
              </button>
            </div>
          </div>

          {/* ── Advanced Filters ── */}
          <AnimatePresence>
            {showFilters && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: "auto", opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                transition={{ duration: 0.2 }}
                className="overflow-hidden"
              >
                <div className="mt-3 pt-3 border-t border-[var(--color-border-subtle)] flex flex-wrap gap-4">
                  {/* Confidence range */}
                  <div className="flex items-center gap-2">
                    <span className="text-[11px] text-[var(--color-text-tertiary)]">Confidence:</span>
                    <input
                      type="range" min={0} max={100} step={5}
                      value={Math.round(filters.confidenceMin * 100)}
                      onChange={(e) => updateFilter("confidenceMin", Number(e.target.value) / 100)}
                      className="w-20 accent-[var(--color-brand-400)]"
                      aria-label="Minimum confidence"
                    />
                    <span className="text-[11px] tabular-nums text-[var(--color-text-secondary)] w-8">
                      {Math.round(filters.confidenceMin * 100)}%
                    </span>
                    <span className="text-[11px] text-[var(--color-text-tertiary)]">–</span>
                    <input
                      type="range" min={0} max={100} step={5}
                      value={Math.round(filters.confidenceMax * 100)}
                      onChange={(e) => updateFilter("confidenceMax", Number(e.target.value) / 100)}
                      className="w-20 accent-[var(--color-brand-400)]"
                      aria-label="Maximum confidence"
                    />
                    <span className="text-[11px] tabular-nums text-[var(--color-text-secondary)] w-8">
                      {Math.round(filters.confidenceMax * 100)}%
                    </span>
                  </div>

                  {/* Date range */}
                  <div className="flex items-center gap-2">
                    <span className="text-[11px] text-[var(--color-text-tertiary)]">From:</span>
                    <input
                      type="date"
                      value={filters.dateFrom}
                      onChange={(e) => updateFilter("dateFrom", e.target.value)}
                      className={cn(
                        "h-7 px-2 text-xs rounded-[var(--radius-sm)] border border-[var(--color-border)]",
                        "bg-[var(--color-surface-2)] text-[var(--color-text-primary)]",
                        "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                      )}
                      aria-label="Filter from date"
                    />
                    <span className="text-[11px] text-[var(--color-text-tertiary)]">To:</span>
                    <input
                      type="date"
                      value={filters.dateTo}
                      onChange={(e) => updateFilter("dateTo", e.target.value)}
                      className={cn(
                        "h-7 px-2 text-xs rounded-[var(--radius-sm)] border border-[var(--color-border)]",
                        "bg-[var(--color-surface-2)] text-[var(--color-text-primary)]",
                        "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                      )}
                      aria-label="Filter to date"
                    />
                  </div>

                  {/* Tag filter */}
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-[11px] text-[var(--color-text-tertiary)]">Tags:</span>
                    <div className="flex flex-wrap gap-1">
                      {tagsData.slice(0, 12).map((tag) => (
                        <button
                          key={tag}
                          onClick={() => {
                            const next = filters.tags.includes(tag)
                              ? filters.tags.filter((t) => t !== tag)
                              : [...filters.tags, tag];
                            updateFilter("tags", next);
                          }}
                          className={cn(
                            "text-[10px] px-2 py-0.5 rounded-full border transition-colors",
                            filters.tags.includes(tag)
                              ? "bg-[var(--color-brand-500)]/20 border-[var(--color-brand-500)]/50 text-[var(--color-brand-300)]"
                              : "border-[var(--color-border)] text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)]"
                          )}
                          aria-pressed={filters.tags.includes(tag)}
                          aria-label={`Filter by tag: ${tag}`}
                        >
                          {tag}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* ── Content ── */}
        <div className="flex-1 flex min-h-0 overflow-hidden">
          {/* Main content area */}
          <div className="flex-1 overflow-y-auto p-6">
            {error ? (
              <ErrorState onRetry={() => refetch()} />
            ) : isLoading ? (
              <div className={cn(
                filters.view === "grid"
                  ? "grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4"
                  : "space-y-2"
              )}>
                {Array.from({ length: 6 }).map((_, i) => <SkeletonCard key={i} />)}
              </div>
            ) : !data?.data.length ? (
              <EmptyState
                icon={<BookOpen size={40} />}
                title="No knowledge found"
                description="Try adjusting your search or filter criteria."
                action={
                  <Button variant="secondary" size="sm" onClick={() => setFilters(DEFAULT_FILTERS)}>
                    Clear filters
                  </Button>
                }
              />
            ) : (
              <AnimatePresence mode="wait">
                {filters.view === "grid" ? (
                  <motion.div
                    key="grid"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4"
                    role="list"
                    aria-label="Knowledge grid"
                  >
                    {data.data.map((k, i) => (
                      <div key={k.id} role="listitem">
                        <KnowledgeCard
                          knowledge={k}
                          program={programMap[k.researchProgramId]}
                          index={i}
                          selected={selectedId === k.id}
                          onClick={() => setSelectedId((prev) => prev === k.id ? null : k.id)}
                        />
                      </div>
                    ))}
                  </motion.div>
                ) : (
                  <motion.div
                    key="table"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                  >
                    <KnowledgeTable
                      items={data.data}
                      programs={programs}
                      selectedId={selectedId ?? undefined}
                      onSelect={(id) => setSelectedId((prev) => prev === id ? null : id)}
                      sortBy={filters.sortBy}
                      sortOrder={filters.sortOrder}
                      onSort={handleSort}
                    />
                  </motion.div>
                )}
              </AnimatePresence>
            )}

            {/* Pagination */}
            {data && data.total > PAGE_SIZE && (
              <div className="mt-6 flex items-center justify-center gap-2" role="navigation" aria-label="Pagination">
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  disabled={page === 1}
                  aria-label="Previous page"
                >
                  Previous
                </Button>
                <span className="text-xs text-[var(--color-text-tertiary)]">
                  Page {page} of {Math.ceil(data.total / PAGE_SIZE)}
                </span>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => setPage((p) => p + 1)}
                  disabled={!data.hasMore}
                  aria-label="Next page"
                >
                  Next
                </Button>
              </div>
            )}
          </div>

          {/* ── Detail Panel ── */}
          <KnowledgeSummaryPanel
            knowledge={selectedKnowledge}
            program={selectedKnowledge ? programMap[selectedKnowledge.researchProgramId] : undefined}
            hypotheses={selectedHypotheses ?? []}
            onClose={() => setSelectedId(null)}
            onViewDetail={(id) => { window.location.href = `/knowledge/${id}`; }}
          />
        </div>
      </div>
    </div>
  );
}
