"use client";

import { motion } from "framer-motion";
import { Link2, ExternalLink, GitCompare, CheckCircle, Clock, AlertCircle } from "lucide-react";
import { Card } from "@/components/design-system/Card";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { Avatar } from "@/components/design-system/Avatar";
import { Button } from "@/components/design-system/Button";
import { ConfidenceBadge } from "./ConfidenceIndicator";
import { formatRelativeTime, cn } from "@/lib/utils";
import type { RichEvidence } from "@/types/evidence";

const TYPE_VARIANT: Record<string, string> = {
  quantitative: "brand",
  qualitative: "default",
  statistical: "info",
  computational: "success",
  observational: "warning",
};

const VALIDATION_ICON: Record<string, React.ReactNode> = {
  passed: <CheckCircle size={12} className="text-[var(--color-success)]" />,
  conditionally_passed: <AlertCircle size={12} className="text-[var(--color-warning)]" />,
  in_review: <Clock size={12} className="text-[var(--color-info)]" />,
  pending: <Clock size={12} className="text-[var(--color-text-disabled)]" />,
  failed: <AlertCircle size={12} className="text-[var(--color-error)]" />,
};

interface EvidenceCardProps {
  evidence: RichEvidence;
  index?: number;
  selected?: boolean;
  onSelect?: (id: string) => void;
  onCompare?: (id: string) => void;
  onOpen?: (id: string) => void;
  compact?: boolean;
  className?: string;
}

export function EvidenceCard({
  evidence: ev,
  index = 0,
  selected = false,
  onSelect,
  onCompare,
  onOpen,
  compact = false,
  className,
}: EvidenceCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: Math.min(index * 0.04, 0.5), duration: 0.25 }}
      layout
      className={className}
    >
      <Card
        hover
        selected={selected}
        padding="none"
        className="h-full flex flex-col group"
        onClick={() => onOpen?.(ev.id)}
        tabIndex={0}
        role="article"
        aria-label={`Evidence: ${ev.title}`}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            onOpen?.(ev.id);
          }
        }}
      >
        {/* Header */}
        <div className="p-4 flex-1 space-y-3">
          {/* Top row: ID + type badge + confidence */}
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-2 mb-1.5 flex-wrap">
                <span className="text-[10px] font-mono text-[var(--color-text-disabled)] tracking-wider">
                  {ev.id}
                </span>
                <Badge variant={(TYPE_VARIANT[ev.type] ?? "default") as any} className="text-[10px] py-0 px-1.5">
                  {ev.type}
                </Badge>
                <span className="text-[10px] text-[var(--color-text-disabled)]">
                  v{ev.version}
                </span>
              </div>
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)] leading-snug line-clamp-2">
                {ev.title}
              </h3>
            </div>
            <ConfidenceBadge value={ev.confidence} className="shrink-0 mt-0.5" />
          </div>

          {/* Summary */}
          {!compact && (
            <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed line-clamp-2">
              {ev.summary}
            </p>
          )}

          {/* Links row */}
          <div className="flex items-center gap-3 text-[10px] text-[var(--color-text-disabled)]">
            <span className="font-mono flex items-center gap-1">
              <Link2 size={10} />
              {ev.experimentId}
            </span>
            <span>·</span>
            <span className="truncate max-w-[100px]" title={ev.researchProgram}>
              {ev.researchProgram.split("-").slice(0, 2).join("-")}
            </span>
          </div>

          {/* Tags */}
          <div className="flex flex-wrap gap-1">
            {ev.tags.slice(0, compact ? 2 : 4).map((tag) => (
              <Badge key={tag} variant="outline" className="text-[9px] py-0 px-1.5 h-4">
                {tag}
              </Badge>
            ))}
            {ev.tags.length > (compact ? 2 : 4) && (
              <span className="text-[9px] text-[var(--color-text-disabled)]">
                +{ev.tags.length - (compact ? 2 : 4)}
              </span>
            )}
          </div>

          {/* Metrics chips (if available) */}
          {!compact && ev.metrics.sharpe !== undefined && (
            <div className="flex items-center gap-2 flex-wrap">
              {ev.metrics.sharpe !== undefined && (
                <MetricChip label="Sharpe" value={ev.metrics.sharpe.toFixed(2)} />
              )}
              {ev.metrics.returns !== undefined && (
                <MetricChip label="Return" value={`${(ev.metrics.returns * 100).toFixed(1)}%`} positive={ev.metrics.returns > 0} />
              )}
              {ev.metrics.maxDrawdown !== undefined && (
                <MetricChip label="MaxDD" value={`${(ev.metrics.maxDrawdown * 100).toFixed(1)}%`} positive={false} />
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <div
          className={cn(
            "border-t border-[var(--color-border-subtle)] px-4 py-2.5",
            "flex items-center justify-between gap-3"
          )}
          onClick={(e) => e.stopPropagation()}
        >
          <div className="flex items-center gap-2 min-w-0">
            <Avatar name={ev.researcher.name} size="xs" />
            <span className="text-[11px] text-[var(--color-text-tertiary)] truncate">
              {ev.researcher.name.split(" ")[0]}
            </span>
            <span className="text-[var(--color-border)]">·</span>
            <span className="flex items-center gap-1 text-[10px] text-[var(--color-text-disabled)]">
              {VALIDATION_ICON[ev.validationStatus]}
              <StatusBadge status={ev.validationStatus} variant="dot" />
            </span>
          </div>
          <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
            {onSelect && (
              <Button
                variant="ghost"
                size="icon-sm"
                onClick={() => onSelect(ev.id)}
                title="Select"
                aria-label={`Select ${ev.id}`}
              >
                <CheckCircle size={13} />
              </Button>
            )}
            {onCompare && (
              <Button
                variant="ghost"
                size="icon-sm"
                onClick={() => onCompare(ev.id)}
                title="Add to comparison"
                aria-label={`Compare ${ev.id}`}
              >
                <GitCompare size={13} />
              </Button>
            )}
            <Button
              variant="ghost"
              size="icon-sm"
              onClick={() => onOpen?.(ev.id)}
              title="Open detail"
              aria-label={`Open ${ev.id}`}
            >
              <ExternalLink size={13} />
            </Button>
          </div>
          <span className="text-[10px] text-[var(--color-text-disabled)] shrink-0">
            {formatRelativeTime(ev.updatedAt)}
          </span>
        </div>
      </Card>
    </motion.div>
  );
}

function MetricChip({
  label,
  value,
  positive,
}: {
  label: string;
  value: string;
  positive?: boolean;
}) {
  const color =
    positive === true
      ? "text-[var(--color-success)]"
      : positive === false
      ? "text-[var(--color-error)]"
      : "text-[var(--color-text-secondary)]";

  return (
    <span className="inline-flex items-center gap-1 rounded px-1.5 py-0.5 bg-[var(--color-surface-2)] border border-[var(--color-border-subtle)]">
      <span className="text-[9px] text-[var(--color-text-disabled)]">{label}</span>
      <span className={cn("text-[10px] font-semibold tabular-nums font-mono", color)}>{value}</span>
    </span>
  );
}
