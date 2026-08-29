"use client";

import { motion } from "framer-motion";
import { TrendingUp, TrendingDown, AlertTriangle, BookOpen, CheckCircle2, FlaskConical } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatRelativeTime } from "@/lib/utils";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { ProgressRing } from "@/components/design-system/ProgressRing";
import { Avatar } from "@/components/design-system/Avatar";
import { ResearchProgramBadge } from "./ResearchProgramBadge";
import type { KnowledgeEntity } from "@/types/knowledge";
import type { ResearchProgram } from "@/types/knowledge";

interface KnowledgeCardProps {
  knowledge: KnowledgeEntity;
  program?: ResearchProgram | undefined;
  onClick?: (() => void) | undefined;
  selected?: boolean | undefined;
  index?: number | undefined;
  className?: string | undefined;
}

const STATUS_ICONS = {
  established: CheckCircle2,
  theory: FlaskConical,
  hypothesis: AlertTriangle,
  refuted: TrendingDown,
};

const CONFIDENCE_COLOR = (c: number) =>
  c >= 0.85
    ? "oklch(0.65 0.18 150)"
    : c >= 0.65
    ? "oklch(0.62 0.18 240)"
    : c >= 0.45
    ? "oklch(0.72 0.18 70)"
    : "oklch(0.60 0.22 20)";

export function KnowledgeCard({
  knowledge: k,
  program,
  onClick,
  selected,
  index = 0,
  className,
}: KnowledgeCardProps) {
  const StatusIcon = STATUS_ICONS[k.status] ?? BookOpen;
  const hasContradictions =
    k.contradictingEvidence.length > 0 || k.contradictingHypotheses.length > 0;

  return (
    <motion.article
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2, delay: index * 0.03 }}
      role="button"
      tabIndex={0}
      aria-selected={selected}
      aria-label={`Knowledge: ${k.title}`}
      onClick={onClick}
      onKeyDown={(e) => e.key === "Enter" && onClick?.()}
      className={cn(
        "group relative flex flex-col rounded-[var(--radius-lg)] border bg-[var(--color-surface-1)]",
        "shadow-[var(--shadow-card)] transition-all duration-200 outline-none",
        "hover:bg-[var(--color-surface-2)] hover:shadow-[var(--shadow-panel)]",
        "focus-visible:ring-2 focus-visible:ring-[var(--color-brand-400)]",
        selected
          ? "border-[var(--color-brand-500)] ring-1 ring-[var(--color-brand-500)]/30"
          : "border-[var(--color-border)]",
        onClick && "cursor-pointer",
        className
      )}
    >
      {/* Top section */}
      <div className="p-4 flex-1 space-y-3">
        {/* Header row */}
        <div className="flex items-start gap-3">
          <div className="flex-1 min-w-0 space-y-1.5">
            {/* ID + Status row */}
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-[10px] font-mono text-[var(--color-text-tertiary)] tabular-nums">
                {k.id}
              </span>
              <StatusBadge status={k.status} />
              {hasContradictions && (
                <span
                  className="inline-flex items-center gap-1 text-[10px] text-[var(--color-warning)] bg-[var(--color-warning)]/10 border border-[var(--color-warning)]/20 rounded-full px-1.5 py-0"
                  aria-label="Has contradictions"
                >
                  <AlertTriangle size={9} />
                  Contradicted
                </span>
              )}
            </div>
            {/* Title */}
            <h3 className="text-[13px] font-semibold text-[var(--color-text-primary)] leading-snug line-clamp-2 group-hover:text-[var(--color-brand-300)] transition-colors">
              {k.title}
            </h3>
          </div>

          {/* Confidence ring */}
          <div className="shrink-0">
            <ProgressRing
              value={k.confidence}
              size={44}
              strokeWidth={4}
              label={`${Math.round(k.confidence * 100)}%`}
              color={CONFIDENCE_COLOR(k.confidence)}
              aria-label={`Confidence: ${Math.round(k.confidence * 100)}%`}
            />
          </div>
        </div>

        {/* Summary */}
        <p className="text-[11px] text-[var(--color-text-secondary)] leading-relaxed line-clamp-3">
          {k.summary}
        </p>

        {/* Evidence counts */}
        <div className="flex items-center gap-4 text-[11px]">
          <span className="flex items-center gap-1 text-[var(--color-success)]">
            <TrendingUp size={11} />
            {k.supportingEvidence.length} supporting
          </span>
          {hasContradictions && (
            <span className="flex items-center gap-1 text-[var(--color-error)]">
              <TrendingDown size={11} />
              {k.contradictingEvidence.length + k.contradictingHypotheses.length} contradicting
            </span>
          )}
          <span className="text-[var(--color-text-tertiary)]">
            {k.citations} citations
          </span>
        </div>

        {/* Tags */}
        <div className="flex flex-wrap gap-1" aria-label="Tags">
          {k.tags.slice(0, 4).map((tag) => (
            <Badge
              key={tag}
              variant="outline"
              className="text-[10px] py-0 px-1.5 cursor-default"
            >
              {tag}
            </Badge>
          ))}
          {k.tags.length > 4 && (
            <span className="text-[10px] text-[var(--color-text-disabled)]">
              +{k.tags.length - 4}
            </span>
          )}
        </div>
      </div>

      {/* Footer */}
      <div className="border-t border-[var(--color-border-subtle)] px-4 py-2.5 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <Avatar name={k.researcherId} size="xs" />
          {program && (
            <ResearchProgramBadge program={program} size="xs" />
          )}
        </div>
        <time
          className="text-[10px] text-[var(--color-text-disabled)] whitespace-nowrap"
          dateTime={k.updatedAt}
        >
          {formatRelativeTime(k.updatedAt)}
        </time>
      </div>
    </motion.article>
  );
}
