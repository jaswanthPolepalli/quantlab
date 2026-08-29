"use client";

import { useState, useCallback, useEffect } from "react";
import { useQuery, useInfiniteQuery } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import { LayoutGrid, List, GitCompare, X, BarChart2, Network, Clock, FileSearch } from "lucide-react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/design-system/Button";
import { Badge } from "@/components/design-system/Badge";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/design-system/Card";
import { Skeleton } from "@/components/design-system/Skeleton";
import { EmptyState, ErrorState } from "@/components/design-system/EmptyState";
import { EvidenceGrid } from "@/components/evidence/EvidenceGrid";
import { EvidenceTable } from "@/components/evidence/EvidenceTable";
import { FilterBar } from "@/components/evidence/FilterBar";
import { SavedViewSelector } from "@/components/evidence/SavedViewSelector";
import { EvidenceMetadataPanel } from "@/components/evidence/EvidenceMetadataPanel";
import { EvidenceGrowthChart, EvidenceTypeChart, ValidationOutcomeChart } from "@/components/evidence/ConfidenceChart";
import { evidenceExplorerService } from "@/lib/mock/services.evidence";
import { DEFAULT_FILTERS } from "@/types/evidence";
import type { EvidenceFilters, EvidenceSort, EvidenceViewMode, SavedView, RichEvidence, EvidenceSortField } from "@/types/evidence";
import { cn } from "@/lib/utils";

const PAGE_SIZE = 20;

export default function EvidencePage() {
  const router = useRouter();

  // ── State ─────────────────────────────────────────────────────────────────
  const [viewMode, setViewMode] = useState<EvidenceViewMode>("grid");
  const [filters, setFilters] = useState<EvidenceFilters>(DEFAULT_FILTERS);
  const [sort, setSort] = useState<EvidenceSort>({ field: "updatedAt", direction: "desc" });
  const [savedViewId, setSavedViewId] = useState("all");
  const [compareIds, setCompareIds] = useState<Set<string>>(new Set());
  const [detailId, setDetailId] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [allEvidence, setAllEvidence] = useState<RichEvidence[]>([]);
  const [showStats, setShowStats] = useState(true);

  // ── Queries ───────────────────────────────────────────────────────────────
  const filterOpts = useQuery({
    queryKey: ["evidence-filter-opts"],
    queryFn: () => evidenceExplorerService.getFilterOptions(),
  });

  const statsQuery = useQuery({
    queryKey: ["evidence-stats"],
    queryFn: () => evidenceExplorerService.getStats(),
  });

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["evidence-list", filters, sort, page],
    queryFn: () => evidenceExplorerService.list(page, PAGE_SIZE, filters, sort),
  });

  const detailQuery = useQuery({
    queryKey: ["evidence-detail", detailId],
    queryFn: () => (detailId ? evidenceExplorerService.getById(detailId) : null),
    enabled: !!detailId,
  });

  // Accumulate pages for infinite scroll
  useEffect(() => {
    if (!data) return;
    if (page === 1) {
      setAllEvidence(data.data);
    } else {
      setAllEvidence((prev) => {
        const ids = new Set(prev.map((e) => e.id));
        return [...prev, ...data.data.filter((e) => !ids.has(e.id))];
      });
    }
  }, [data, page]);

  // Reset page on filter/sort change
  useEffect(() => {
    setPage(1);
    setAllEvidence([]);
  }, [filters, sort]);

  // ── Handlers ──────────────────────────────────────────────────────────────
  const handleFilterChange = useCallback((partial: Partial<EvidenceFilters>) => {
    setFilters((prev) => ({ ...prev, ...partial }));
  }, []);

  const handleSortChange = useCallback((field: EvidenceSortField) => {
    setSort((prev) => ({
      field,
      direction: prev.field === field && prev.direction === "asc" ? "desc" : "asc",
    }));
  }, []);

  const handleToggleCompare = useCallback((id: string) => {
    setCompareIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else if (next.size < 4) {
        next.add(id);
      }
      return next;
    });
  }, []);

  const handleSelectView = useCallback((view: SavedView) => {
    setSavedViewId(view.id);
    setFilters(view.filters);
    setSort(view.sort);
    setViewMode(view.viewMode);
  }, []);

  const handleNavigateCompare = useCallback(() => {
    if (compareIds.size >= 2) {
      const ids = [...compareIds].join(",");
      router.push(`/evidence/compare?ids=${ids}`);
    }
  }, [compareIds, router]);

  const activeFilterCount = [
    filters.types.length > 0,
    filters.validationStatuses.length > 0,
    filters.researchPrograms.length > 0,
    filters.datasets.length > 0,
    filters.researchers.length > 0,
    filters.tags.length > 0,
    filters.confidenceMin > 0,
    filters.confidenceMax < 1,
    !!filters.dateFrom,
    !!filters.dateTo,
    !!filters.search,
  ].filter(Boolean).length;

  return (
    <div className="flex h-full">
      {/* Main content */}
      <div className={cn("flex-1 min-w-0 flex flex-col overflow-hidden transition-all duration-300", detailId ? "md:mr-[420px]" : "")}>
        <div className="p-6 space-y-5 overflow-y-auto h-full">
          {/* Page header */}
          <div className="flex items-start justify-between gap-4 flex-wrap">
            <div>
              <h1 className="text-2xl font-bold text-[var(--color-text-primary)] tracking-tight flex items-center gap-2">
                <FileSearch size={22} className="text-[var(--color-brand-400)]" />
                Evidence Explorer
              </h1>
              <p className="text-sm text-[var(--color-text-tertiary)] mt-0.5">
                {data ? (
                  <>Browse, inspect, compare and analyze <span className="text-[var(--color-text-primary)] font-medium">{data.total}</span> evidence records</>
                ) : (
                  "Loading evidence records…"
                )}
              </p>
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <Button variant="ghost" size="sm" onClick={() => setShowStats(!showStats)}>
                <BarChart2 size={13} />
                {showStats ? "Hide" : "Show"} Stats
              </Button>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => router.push("/evidence/timeline")}
              >
                <Clock size={13} />
                Timeline
              </Button>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => router.push("/evidence/relationships")}
              >
                <Network size={13} />
                Graph
              </Button>
              {compareIds.size >= 2 && (
                <Button variant="primary" size="sm" onClick={handleNavigateCompare}>
                  <GitCompare size={13} />
                  Compare ({compareIds.size})
                </Button>
              )}
            </div>
          </div>

          {/* Stats strip */}
          <AnimatePresence>
            {showStats && statsQuery.data && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                exit={{ opacity: 0, height: 0 }}
                className="grid grid-cols-1 md:grid-cols-3 gap-4"
              >
                <Card padding="md">
                  <CardHeader>
                    <CardTitle>Evidence Growth</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <EvidenceGrowthChart data={statsQuery.data.growthByMonth} height={140} />
                  </CardContent>
                </Card>
                <Card padding="md">
                  <CardHeader>
                    <CardTitle>Type Distribution</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <EvidenceTypeChart data={statsQuery.data.typeDistribution} height={140} />
                  </CardContent>
                </Card>
                <Card padding="md">
                  <CardHeader>
                    <CardTitle>Validation Outcomes</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ValidationOutcomeChart data={statsQuery.data.validationOutcomes} height={140} />
                  </CardContent>
                </Card>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Toolbar */}
          <div className="space-y-3">
            <FilterBar
              filters={filters}
              onChange={handleFilterChange}
              onReset={() => setFilters(DEFAULT_FILTERS)}
              researchPrograms={filterOpts.data?.researchPrograms ?? []}
              tags={filterOpts.data?.tags ?? []}
              researchers={filterOpts.data?.researchers ?? []}
              datasets={(filterOpts.data?.datasets ?? []).map((d) => ({ id: d.id, name: d.name }))}
              activeCount={activeFilterCount}
            />

            <div className="flex items-center justify-between gap-2 flex-wrap">
              <div className="flex items-center gap-2">
                <SavedViewSelector
                  activeViewId={savedViewId}
                  filters={filters}
                  sort={sort}
                  viewMode={viewMode}
                  onSelectView={handleSelectView}
                />
                {data && (
                  <span className="text-xs text-[var(--color-text-disabled)]">
                    {allEvidence.length} of {data.total} records
                  </span>
                )}
              </div>

              <div className="flex items-center gap-1 bg-[var(--color-surface-2)] rounded-lg p-0.5 border border-[var(--color-border)]">
                <button
                  onClick={() => setViewMode("grid")}
                  aria-pressed={viewMode === "grid"}
                  aria-label="Grid view"
                  className={cn(
                    "p-1.5 rounded transition-all",
                    viewMode === "grid" ? "bg-[var(--color-surface-3)] text-[var(--color-text-primary)]" : "text-[var(--color-text-disabled)] hover:text-[var(--color-text-secondary)]"
                  )}
                >
                  <LayoutGrid size={15} />
                </button>
                <button
                  onClick={() => setViewMode("list")}
                  aria-pressed={viewMode === "list"}
                  aria-label="List view"
                  className={cn(
                    "p-1.5 rounded transition-all",
                    viewMode === "list" ? "bg-[var(--color-surface-3)] text-[var(--color-text-primary)]" : "text-[var(--color-text-disabled)] hover:text-[var(--color-text-secondary)]"
                  )}
                >
                  <List size={15} />
                </button>
              </div>
            </div>
          </div>

          {/* Compare strip */}
          <AnimatePresence>
            {compareIds.size > 0 && (
              <motion.div
                initial={{ opacity: 0, y: -8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                className="flex items-center gap-2 p-2.5 rounded-lg border border-[var(--color-info)]/40 bg-[var(--color-info)]/10"
              >
                <GitCompare size={14} className="text-[var(--color-info)]" />
                <span className="text-xs text-[var(--color-info)]">
                  {compareIds.size} evidence record{compareIds.size !== 1 ? "s" : ""} selected for comparison
                  {compareIds.size < 2 && " — add 1 more to compare"}
                </span>
                <div className="flex items-center gap-1 ml-auto">
                  {compareIds.size >= 2 && (
                    <Button variant="secondary" size="sm" onClick={handleNavigateCompare}>
                      <GitCompare size={12} /> Compare Now
                    </Button>
                  )}
                  <Button variant="ghost" size="icon-sm" onClick={() => setCompareIds(new Set())} aria-label="Clear comparison">
                    <X size={13} />
                  </Button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Evidence list / grid */}
          {error ? (
            <ErrorState onRetry={() => refetch()} />
          ) : isLoading && page === 1 ? (
            <div className={cn(
              viewMode === "grid"
                ? "grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4"
                : "space-y-2"
            )}>
              {Array.from({ length: 9 }).map((_, i) => (
                <Skeleton key={i} className="h-48 rounded-xl" />
              ))}
            </div>
          ) : allEvidence.length === 0 ? (
            <EmptyState
              icon={<FileSearch size={40} />}
              title="No evidence records found"
              description="Try adjusting your filters or search terms."
              action={
                activeFilterCount > 0 ? (
                  <Button variant="secondary" size="sm" onClick={() => setFilters(DEFAULT_FILTERS)}>
                    Clear filters
                  </Button>
                ) : undefined
              }
            />
          ) : viewMode === "grid" ? (
            <EvidenceGrid
              evidence={allEvidence}
              compareIds={compareIds}
              selectedId={detailId ?? undefined}
              onOpen={setDetailId}
              onCompare={handleToggleCompare}
              hasMore={data?.hasMore ?? false}
              isLoadingMore={isLoading && page > 1}
              onLoadMore={() => setPage((p) => p + 1)}
            />
          ) : (
            <Card padding="none" className="overflow-hidden">
              <EvidenceTable
                evidence={allEvidence}
                sort={sort}
                onSort={handleSortChange}
                compareIds={compareIds}
                onCompare={handleToggleCompare}
                onOpen={setDetailId}
              />
              {(data?.hasMore ?? false) && (
                <div className="p-4 border-t border-[var(--color-border-subtle)] flex justify-center">
                  <Button variant="secondary" size="sm" onClick={() => setPage((p) => p + 1)} isLoading={isLoading && page > 1}>
                    Load more
                  </Button>
                </div>
              )}
            </Card>
          )}
        </div>
      </div>

      {/* Detail drawer */}
      <AnimatePresence>
        {detailId && (
          <motion.aside
            key="detail-drawer"
            initial={{ x: "100%", opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: "100%", opacity: 0 }}
            transition={{ type: "spring", damping: 30, stiffness: 300 }}
            className="fixed right-0 top-[var(--spacing-topbar)] bottom-0 w-full md:w-[420px] z-30 border-l border-[var(--color-border)] shadow-[var(--shadow-command)]"
            role="complementary"
            aria-label="Evidence detail panel"
          >
            {detailQuery.data ? (
              <EvidenceMetadataPanel
                evidence={detailQuery.data}
                onClose={() => setDetailId(null)}
                onCompare={handleToggleCompare}
                mode="drawer"
              />
            ) : (
              <div className="h-full bg-[var(--color-surface-1)] flex flex-col gap-3 p-5">
                {Array.from({ length: 6 }).map((_, i) => (
                  <Skeleton key={i} className="h-8 rounded" />
                ))}
              </div>
            )}
          </motion.aside>
        )}
      </AnimatePresence>
    </div>
  );
}
