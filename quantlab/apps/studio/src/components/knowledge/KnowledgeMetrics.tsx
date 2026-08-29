"use client";

import { motion } from "framer-motion";
import { BookOpen, CheckCircle2, FlaskConical, AlertTriangle, TrendingDown } from "lucide-react";
import { cn, formatPercent } from "@/lib/utils";

interface KnowledgeMetricsProps {
  total: number;
  byStatus: { established: number; theory: number; hypothesis: number; refuted: number };
  avgConfidence: number;
  withContradictions: number;
  className?: string | undefined;
}

const METRICS = (m: KnowledgeMetricsProps) => [
  {
    label: "Total Knowledge",
    value: m.total,
    icon: BookOpen,
    color: "var(--color-brand-400)",
    bg: "var(--color-brand-500)/10",
  },
  {
    label: "Established",
    value: m.byStatus.established,
    icon: CheckCircle2,
    color: "var(--color-success)",
    bg: "var(--color-success)/10",
    sub: `${((m.byStatus.established / Math.max(1, m.total)) * 100).toFixed(0)}% of total`,
  },
  {
    label: "Theories",
    value: m.byStatus.theory,
    icon: FlaskConical,
    color: "var(--color-info)",
    bg: "var(--color-info)/10",
  },
  {
    label: "Hypotheses",
    value: m.byStatus.hypothesis,
    icon: AlertTriangle,
    color: "var(--color-warning)",
    bg: "var(--color-warning)/10",
  },
  {
    label: "Avg Confidence",
    value: formatPercent(m.avgConfidence),
    icon: TrendingDown,
    color: m.avgConfidence >= 0.75 ? "var(--color-success)" : "var(--color-warning)",
    bg: "var(--color-surface-3)",
    isText: true,
  },
  {
    label: "Contradicted",
    value: m.withContradictions,
    icon: AlertTriangle,
    color: "var(--color-error)",
    bg: "var(--color-error)/10",
    sub: `${((m.withContradictions / Math.max(1, m.total)) * 100).toFixed(0)}% of total`,
  },
];

export function KnowledgeMetrics({
  total,
  byStatus,
  avgConfidence,
  withContradictions,
  className,
}: KnowledgeMetricsProps) {
  const metrics = METRICS({ total, byStatus, avgConfidence, withContradictions, className });

  return (
    <div
      className={cn("grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-6", className)}
      role="region"
      aria-label="Knowledge metrics"
    >
      {metrics.map((m, i) => {
        const Icon = m.icon;
        return (
          <motion.div
            key={m.label}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-1)] p-3 space-y-2"
            aria-label={`${m.label}: ${m.value}`}
          >
            <div
              className="h-7 w-7 rounded-[var(--radius-sm)] flex items-center justify-center"
              style={{ backgroundColor: `${m.color}18` }}
            >
              <Icon size={14} style={{ color: m.color }} aria-hidden />
            </div>
            <div>
              <div
                className={cn("font-bold tabular-nums", m.isText ? "text-lg" : "text-2xl")}
                style={{ color: m.color }}
              >
                {m.value}
              </div>
              <div className="text-[10px] text-[var(--color-text-tertiary)] mt-0.5">{m.label}</div>
              {m.sub && (
                <div className="text-[9px] text-[var(--color-text-disabled)] mt-0.5">{m.sub}</div>
              )}
            </div>
          </motion.div>
        );
      })}
    </div>
  );
}
