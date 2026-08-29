"use client";

import { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  FileText, Hash, Clock, ChevronDown, ChevronUp,
  GitBranch, Eye, CheckCircle2, Flag, History,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Card, Badge } from "@/components/design-system";
import { ConfidenceIndicator } from "@/components/research/ConfidenceIndicator";
import { RelationshipCard } from "@/components/research/RelationshipCard";
import { useResearchStore } from "@/lib/store/research";
import { evidenceReviewService } from "@/lib/mock/services.research";
import { evidenceService } from "@/lib/mock/services";
import { MOCK_EVIDENCE_REVIEWS } from "@/lib/mock/research";
import type { EvidenceReview, EvidenceVersion } from "@/types/research";
import type { Evidence } from "@/types";

const REVIEW_STATUS_CONFIG = {
  pending: { label: "Pending", badge: "outline" as const, icon: Clock },
  reviewed: { label: "Reviewed", badge: "info" as const, icon: Eye },
  approved: { label: "Approved", badge: "success" as const, icon: CheckCircle2 },
  flagged: { label: "Flagged", badge: "error" as const, icon: Flag },
};

function VersionHistoryRow({ version, index }: { version: EvidenceVersion; index: number }) {
  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.06 }}
      className="flex items-start gap-3 py-2 border-b border-[var(--color-border-subtle)] last:border-0"
    >
      <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-[var(--color-surface-3)] text-[10px] font-bold text-[var(--color-text-secondary)]">
        v{version.version}
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-[11px] font-medium text-[var(--color-text-primary)]">{version.changeNote}</span>
          <span className="text-[10px] text-[var(--color-text-disabled)] tabular-nums">
            {new Date(version.createdAt).toLocaleDateString()}
          </span>
        </div>
        <div className="flex items-center gap-1.5 mt-0.5">
          <Hash size={10} className="text-[var(--color-text-disabled)]" />
          <span className="text-[10px] font-mono text-[var(--color-text-disabled)] truncate">
            {version.checksum.algorithm}:{version.checksum.value.substring(0, 16)}…
          </span>
        </div>
      </div>
    </motion.div>
  );
}

function EvidenceCard({
  review,
  evidence,
  expanded,
  onToggle,
  index,
}: {
  review: EvidenceReview;
  evidence: Evidence | null;
  expanded: boolean;
  onToggle: () => void;
  index: number;
}) {
  const statusCfg = REVIEW_STATUS_CONFIG[review.reviewStatus];
  const StatusIcon = statusCfg.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
    >
      <Card
        padding="md"
        hover
        className="space-y-0"
        onClick={onToggle}
      >
        {/* Header */}
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-3 min-w-0">
            <div className="h-10 w-10 shrink-0 rounded-[var(--radius-md)] bg-[var(--color-brand-500)]/10 flex items-center justify-center">
              <FileText size={18} className="text-[var(--color-brand-400)]" />
            </div>
            <div className="min-w-0">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-xs font-bold font-mono text-[var(--color-brand-300)]">
                  {review.evidenceId}
                </span>
                <Badge variant={statusCfg.badge} className="text-[9px]">
                  <StatusIcon size={10} />
                  {statusCfg.label}
                </Badge>
              </div>
              {evidence && (
                <p className="text-sm font-semibold text-[var(--color-text-primary)] mt-0.5 leading-snug">
                  {evidence.title}
                </p>
              )}
              {evidence && (
                <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5 line-clamp-2">
                  {evidence.summary}
                </p>
              )}
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <ConfidenceIndicator score={review.confidenceScore} size="sm" />
            {expanded ? (
              <ChevronUp size={14} className="text-[var(--color-text-tertiary)]" />
            ) : (
              <ChevronDown size={14} className="text-[var(--color-text-tertiary)]" />
            )}
          </div>
        </div>

        {/* Expanded content */}
        <AnimatePresence>
          {expanded && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.25 }}
              className="overflow-hidden"
            >
              <div className="pt-4 mt-4 border-t border-[var(--color-border-subtle)] space-y-5"
                onClick={(e) => e.stopPropagation()}
              >
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
                  {/* Integrity */}
                  <div className="space-y-2">
                    <h4 className="text-xs font-semibold text-[var(--color-text-secondary)] uppercase tracking-wide flex items-center gap-1.5">
                      <Hash size={12} />
                      Integrity
                    </h4>
                    <div className="rounded-[var(--radius-md)] bg-[var(--color-surface-0)] border border-[var(--color-border)] p-3">
                      <p className="text-[10px] text-[var(--color-text-tertiary)] uppercase tracking-wide mb-1">
                        {review.checksum.algorithm}
                      </p>
                      <p className="text-[11px] font-mono text-[var(--color-text-secondary)] break-all leading-relaxed">
                        {review.checksum.value}
                      </p>
                    </div>
                  </div>

                  {/* Confidence breakdown */}
                  <div className="space-y-2">
                    <h4 className="text-xs font-semibold text-[var(--color-text-secondary)] uppercase tracking-wide">
                      Confidence Breakdown
                    </h4>
                    <ConfidenceIndicator
                      score={review.confidenceScore}
                      factors={review.confidenceFactors}
                      showFactors
                      size="sm"
                    />
                  </div>
                </div>

                {/* Relationships */}
                {review.relationships.length > 0 && (
                  <div className="space-y-2">
                    <h4 className="text-xs font-semibold text-[var(--color-text-secondary)] uppercase tracking-wide flex items-center gap-1.5">
                      <GitBranch size={12} />
                      Relationships ({review.relationships.length})
                    </h4>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                      {review.relationships.map((rel, i) => (
                        <RelationshipCard key={rel.id} relationship={rel} index={i} />
                      ))}
                    </div>
                  </div>
                )}

                {/* Version history */}
                {review.versions.length > 0 && (
                  <div className="space-y-2">
                    <h4 className="text-xs font-semibold text-[var(--color-text-secondary)] uppercase tracking-wide flex items-center gap-1.5">
                      <History size={12} />
                      Version History
                    </h4>
                    <div className="rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)] divide-y divide-[var(--color-border-subtle)] overflow-hidden">
                      {review.versions.map((v, i) => (
                        <div key={v.version} className="px-3">
                          <VersionHistoryRow version={v} index={i} />
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Review notes */}
                {review.reviewNotes && (
                  <div className="space-y-1">
                    <h4 className="text-xs font-semibold text-[var(--color-text-secondary)] uppercase tracking-wide">Review Notes</h4>
                    <p className="text-xs text-[var(--color-text-secondary)] bg-[var(--color-surface-2)] rounded-[var(--radius-md)] p-3 leading-relaxed italic">
                      "{review.reviewNotes}"
                    </p>
                  </div>
                )}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </Card>
    </motion.div>
  );
}

export function EvidenceReviewView() {
  const { execution, setEvidenceReviews, evidenceReviews, markStepComplete, goNext, goPrevious } = useResearchStore();
  const [expandedIds, setExpandedIds] = useState<string[]>([]);

  // Fetch evidence reviews for the execution
  const { data: reviews } = useQuery({
    queryKey: ["evidence-reviews", execution?.id],
    queryFn: async () => {
      if (execution?.id) {
        const r = await evidenceReviewService.getForExecution(execution.id);
        return r;
      }
      return MOCK_EVIDENCE_REVIEWS;
    },
    initialData: MOCK_EVIDENCE_REVIEWS,
  });

  // Fetch evidence metadata
  const { data: evidenceData } = useQuery({
    queryKey: ["evidence-list"],
    queryFn: () => evidenceService.list(),
  });

  useEffect(() => {
    if (reviews) setEvidenceReviews(reviews);
  }, [reviews, setEvidenceReviews]);

  const evidenceMap = new Map((evidenceData?.data ?? []).map((e) => [e.id, e]));
  const currentReviews = evidenceReviews.length > 0 ? evidenceReviews : (reviews ?? MOCK_EVIDENCE_REVIEWS);

  const toggleExpand = (id: string) =>
    setExpandedIds((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]);

  const expandAll = () => setExpandedIds(currentReviews.map((r) => r.id));
  const collapseAll = () => setExpandedIds([]);

  const approvedCount = currentReviews.filter((r) => r.reviewStatus === "approved").length;
  const avgConfidence = currentReviews.reduce((sum, r) => sum + r.confidenceScore, 0) / (currentReviews.length || 1);

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="space-y-5 max-w-3xl"
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
            <FileText size={20} className="text-[var(--color-brand-400)]" />
            Evidence Review
          </h2>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
            Review evidence cards, integrity checksums, relationships, confidence scores, and version history.
          </p>
        </div>
        <div className="flex gap-2 shrink-0">
          <Button variant="ghost" size="sm" onClick={expandAll}>Expand All</Button>
          <Button variant="ghost" size="sm" onClick={collapseAll}>Collapse All</Button>
        </div>
      </div>

      {/* Summary stats */}
      <div className="grid grid-cols-3 gap-3">
        <Card padding="sm" className="text-center">
          <p className="text-2xl font-bold tabular-nums text-[var(--color-text-primary)]">{currentReviews.length}</p>
          <p className="text-[10px] text-[var(--color-text-tertiary)] mt-0.5">Evidence Items</p>
        </Card>
        <Card padding="sm" className="text-center">
          <p className="text-2xl font-bold tabular-nums text-[var(--color-success)]">{approvedCount}</p>
          <p className="text-[10px] text-[var(--color-text-tertiary)] mt-0.5">Approved</p>
        </Card>
        <Card padding="sm" className="text-center">
          <p className="text-2xl font-bold tabular-nums text-[var(--color-brand-300)]">
            {Math.round(avgConfidence * 100)}%
          </p>
          <p className="text-[10px] text-[var(--color-text-tertiary)] mt-0.5">Avg Confidence</p>
        </Card>
      </div>

      {/* Evidence cards */}
      <div className="space-y-3">
        {currentReviews.map((review, idx) => (
          <EvidenceCard
            key={review.id}
            review={review}
            evidence={evidenceMap.get(review.evidenceId) ?? null}
            expanded={expandedIds.includes(review.id)}
            onToggle={() => toggleExpand(review.id)}
            index={idx}
          />
        ))}
      </div>

      {/* Footer nav */}
      <div className="flex items-center justify-between pt-2">
        <Button variant="ghost" size="md" onClick={goPrevious}>← Back to Execution</Button>
        <Button
          variant="primary"
          size="md"
          onClick={() => { markStepComplete("evidence"); goNext(); }}
        >
          Continue to Validation →
        </Button>
      </div>
    </motion.div>
  );
}
