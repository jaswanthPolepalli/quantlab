"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Clock } from "lucide-react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/design-system/Button";
import { Skeleton } from "@/components/design-system/Skeleton";
import { ErrorState } from "@/components/design-system/EmptyState";
import { TimelineView } from "@/components/evidence/TimelineView";
import { EvidenceMetadataPanel } from "@/components/evidence/EvidenceMetadataPanel";
import { evidenceExplorerService } from "@/lib/mock/services.evidence";
import { motion, AnimatePresence } from "framer-motion";
import { Card } from "@/components/design-system/Card";

export default function TimelinePage() {
  const router = useRouter();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [timelineFilters, setTimelineFilters] = useState<{
    experimentId?: string;
    hypothesisId?: string;
    datasetId?: string;
    researchProgram?: string;
    dateFrom?: string;
    dateTo?: string;
  }>({});

  const timelineQuery = useQuery({
    queryKey: ["evidence-timeline", timelineFilters],
    queryFn: () => evidenceExplorerService.getTimeline(timelineFilters),
  });

  const detailQuery = useQuery({
    queryKey: ["evidence-detail", selectedId],
    queryFn: () => (selectedId ? evidenceExplorerService.getById(selectedId) : null),
    enabled: !!selectedId,
  });

  return (
    <div className="flex h-full">
      <div className="flex-1 min-w-0 p-6 space-y-5 overflow-y-auto">
        {/* Header */}
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="sm" onClick={() => router.back()}>
            <ArrowLeft size={14} /> Back
          </Button>
          <div>
            <h1 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
              <Clock size={20} className="text-[var(--color-brand-400)]" />
              Evidence Timeline
            </h1>
            <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5">
              Chronological view of evidence creation, validation and updates
            </p>
          </div>
        </div>

        {/* Date range quick filters */}
        <div className="flex items-center gap-3 flex-wrap">
          <span className="text-xs text-[var(--color-text-disabled)]">Date range:</span>
          {[
            { label: "Last 30d", days: 30 },
            { label: "Last 90d", days: 90 },
            { label: "Last 6mo", days: 180 },
            { label: "All time", days: 0 },
          ].map(({ label, days }) => (
            <button
              key={label}
              onClick={() => {
                if (days === 0) {
                  setTimelineFilters({});
                } else {
                  const from = new Date();
                  from.setDate(from.getDate() - days);
                  setTimelineFilters({ dateFrom: from.toISOString().split("T")[0] });
                }
              }}
              className="px-3 py-1 text-xs rounded-full border border-[var(--color-border)] text-[var(--color-text-tertiary)] hover:border-[var(--color-brand-400)] hover:text-[var(--color-brand-300)] transition-all"
            >
              {label}
            </button>
          ))}
        </div>

        {timelineQuery.isLoading ? (
          <div className="space-y-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-16 rounded-xl" />
            ))}
          </div>
        ) : timelineQuery.error ? (
          <ErrorState onRetry={() => timelineQuery.refetch()} />
        ) : (
          <TimelineView
            events={timelineQuery.data ?? []}
            onSelectEvidence={setSelectedId}
          />
        )}
      </div>

      {/* Detail panel */}
      <AnimatePresence>
        {selectedId && (
          <motion.aside
            key="timeline-detail"
            initial={{ x: "100%", opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: "100%", opacity: 0 }}
            transition={{ type: "spring", damping: 30, stiffness: 300 }}
            className="w-full md:w-[400px] shrink-0 border-l border-[var(--color-border)] h-full overflow-auto"
          >
            {detailQuery.data ? (
              <EvidenceMetadataPanel
                evidence={detailQuery.data}
                onClose={() => setSelectedId(null)}
                mode="drawer"
              />
            ) : (
              <Card padding="md" className="m-4">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Skeleton key={i} className="h-8 mb-2 rounded" />
                ))}
              </Card>
            )}
          </motion.aside>
        )}
      </AnimatePresence>
    </div>
  );
}
