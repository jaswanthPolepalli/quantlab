"use client";

import { motion } from "framer-motion";
import { AlertTriangle, FlaskConical, FileText, ShieldX, ChevronRight } from "lucide-react";
import { cn, formatDate } from "@/lib/utils";
import type { Contradiction } from "@/types/knowledge";

interface ContradictionPanelProps {
  contradictions: Contradiction[];
  compact?: boolean;
  onSelect?: (id: string) => void;
  className?: string;
}

const SEVERITY_STYLES = {
  major: {
    bg: "bg-[var(--color-error)]/8",
    border: "border-[var(--color-error)]/30",
    badge: "text-[var(--color-error)] bg-[var(--color-error)]/10 border-[var(--color-error)]/20",
    icon: "text-[var(--color-error)]",
  },
  moderate: {
    bg: "bg-[var(--color-warning)]/8",
    border: "border-[var(--color-warning)]/30",
    badge: "text-[var(--color-warning)] bg-[var(--color-warning)]/10 border-[var(--color-warning)]/20",
    icon: "text-[var(--color-warning)]",
  },
  minor: {
    bg: "bg-[var(--color-surface-2)]",
    border: "border-[var(--color-border)]",
    badge: "text-[var(--color-text-tertiary)] bg-[var(--color-surface-3)] border-[var(--color-border)]",
    icon: "text-[var(--color-text-tertiary)]",
  },
};

const TYPE_ICONS = {
  evidence: FileText,
  hypothesis: FlaskConical,
  validation: ShieldX,
};

const STATUS_DOT = {
  open: "bg-[var(--color-error)] animate-pulse",
  investigating: "bg-[var(--color-warning)]",
  resolved: "bg-[var(--color-success)]",
};

export function ContradictionPanel({
  contradictions,
  compact = false,
  onSelect,
  className,
}: ContradictionPanelProps) {
  if (contradictions.length === 0) {
    return (
      <div className={cn("flex items-center justify-center text-[11px] text-[var(--color-text-disabled)] py-8", className)}>
        No contradictions found
      </div>
    );
  }

  return (
    <ul
      className={cn("space-y-3", className)}
      aria-label="Contradictions list"
    >
      {contradictions.map((c, i) => {
        const styles = SEVERITY_STYLES[c.severity];
        const TypeIcon = TYPE_ICONS[c.type] ?? AlertTriangle;

        return (
          <motion.li
            key={c.id}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            role="listitem"
            aria-label={`Contradiction: ${c.title}`}
          >
            <button
              className={cn(
                "w-full text-left rounded-[var(--radius-lg)] border p-4 space-y-3",
                "transition-all duration-150",
                styles.bg, styles.border,
                onSelect && "hover:shadow-[var(--shadow-card)] cursor-pointer focus-visible:ring-2 focus-visible:ring-[var(--color-brand-400)] outline-none",
                compact && "p-3 space-y-2"
              )}
              onClick={() => onSelect?.(c.id)}
              disabled={!onSelect}
            >
              {/* Header */}
              <div className="flex items-start gap-2">
                <TypeIcon size={14} className={cn("mt-0.5 shrink-0", styles.icon)} aria-hidden />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap mb-1">
                    <span className={cn("text-[10px] font-semibold px-1.5 py-0 rounded-full border capitalize", styles.badge)}>
                      {c.severity}
                    </span>
                    <span className="text-[10px] text-[var(--color-text-tertiary)] capitalize">
                      {c.type}
                    </span>
                    <span className="flex items-center gap-1 text-[10px] text-[var(--color-text-tertiary)] ml-auto">
                      <span className={cn("h-1.5 w-1.5 rounded-full", STATUS_DOT[c.status])} />
                      {c.status}
                    </span>
                  </div>
                  <h4 className="text-[12px] font-semibold text-[var(--color-text-primary)] leading-snug">
                    {c.title}
                  </h4>
                </div>
              </div>

              {/* Conflicting entities */}
              <div className="flex items-start gap-2 text-[11px]">
                <div className="flex-1 rounded-[var(--radius-sm)] bg-[var(--color-surface-3)]/60 p-2 space-y-0.5">
                  <div className="text-[9px] font-semibold uppercase tracking-wider text-[var(--color-text-disabled)]">Entity A</div>
                  <div className="text-[var(--color-text-secondary)] leading-snug line-clamp-2">{c.entityATitle}</div>
                  <div className="font-mono text-[9px] text-[var(--color-text-tertiary)]">{c.entityAId}</div>
                </div>
                <div className="flex items-center justify-center pt-4">
                  <AlertTriangle size={14} className={styles.icon} />
                </div>
                <div className="flex-1 rounded-[var(--radius-sm)] bg-[var(--color-surface-3)]/60 p-2 space-y-0.5">
                  <div className="text-[9px] font-semibold uppercase tracking-wider text-[var(--color-text-disabled)]">Entity B</div>
                  <div className="text-[var(--color-text-secondary)] leading-snug line-clamp-2">{c.entityBTitle}</div>
                  <div className="font-mono text-[9px] text-[var(--color-text-tertiary)]">{c.entityBId}</div>
                </div>
              </div>

              {/* Description */}
              {!compact && (
                <p className="text-[11px] text-[var(--color-text-secondary)] leading-relaxed">
                  {c.description}
                </p>
              )}

              {/* Resolution suggestions */}
              {!compact && c.resolutionSuggestions.length > 0 && (
                <div className="space-y-1">
                  <div className="text-[9px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)]">
                    Resolution suggestions
                  </div>
                  <ul className="space-y-0.5" aria-label="Resolution suggestions">
                    {c.resolutionSuggestions.slice(0, 3).map((s, j) => (
                      <li key={j} className="flex items-start gap-1.5 text-[11px] text-[var(--color-text-secondary)]">
                        <span className="mt-1 h-1 w-1 rounded-full bg-[var(--color-brand-400)] shrink-0" />
                        {s}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Footer */}
              {!compact && (
                <div className="flex items-center justify-between text-[10px] text-[var(--color-text-disabled)]">
                  <span>{formatDate(c.createdAt, "MMM d, yyyy")}</span>
                  {onSelect && <ChevronRight size={12} />}
                </div>
              )}
            </button>
          </motion.li>
        );
      })}
    </ul>
  );
}
