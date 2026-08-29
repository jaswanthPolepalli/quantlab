"use client";

import { motion } from "framer-motion";
import {
  BarChart2, Repeat, Filter, Database, Globe, TrendingDown, DollarSign,
  Clock, Layers, Users, Lightbulb
} from "lucide-react";
import { cn } from "@/lib/utils";
import type { KnowledgeRecommendation, RecommendationType } from "@/types/knowledge";

interface RecommendationPanelProps {
  recommendations: KnowledgeRecommendation[];
  compact?: boolean;
  className?: string;
}

const REC_ICONS: Record<RecommendationType, React.ElementType> = {
  repeat_bearish_regime: Repeat,
  increase_sample_size: BarChart2,
  add_volatility_filter: Filter,
  rerun_updated_dataset: Database,
  validate_additional_markets: Globe,
  reduce_universe: TrendingDown,
  add_transaction_costs: DollarSign,
  extend_time_horizon: Clock,
  add_regime_conditioning: Layers,
  peer_review: Users,
};

const PRIORITY_STYLES = {
  high: "text-[var(--color-error)] bg-[var(--color-error)]/10 border-[var(--color-error)]/20",
  medium: "text-[var(--color-warning)] bg-[var(--color-warning)]/10 border-[var(--color-warning)]/20",
  low: "text-[var(--color-text-tertiary)] bg-[var(--color-surface-3)] border-[var(--color-border)]",
};

const EFFORT_LABELS = { low: "Low effort", medium: "Med effort", high: "High effort" };

export function RecommendationPanel({
  recommendations,
  compact = false,
  className,
}: RecommendationPanelProps) {
  if (recommendations.length === 0) {
    return (
      <div className="text-[11px] text-[var(--color-text-disabled)] text-center py-4">
        No recommendations
      </div>
    );
  }

  return (
    <ul
      className={cn("space-y-2", className)}
      aria-label="Recommendations"
    >
      {recommendations.map((rec, i) => {
        const Icon = REC_ICONS[rec.type] ?? Lightbulb;
        return (
          <motion.li
            key={rec.id}
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className={cn(
              "rounded-[var(--radius-md)] border p-3 space-y-1.5 transition-colors",
              "bg-[var(--color-surface-2)] border-[var(--color-border)]",
              compact && "p-2 space-y-1"
            )}
            role="listitem"
            aria-label={rec.title}
          >
            <div className="flex items-start gap-2">
              <div className="h-6 w-6 rounded-[var(--radius-sm)] bg-[var(--color-brand-500)]/10 flex items-center justify-center shrink-0">
                <Icon size={12} className="text-[var(--color-brand-400)]" aria-hidden />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className={cn("text-[11px] font-semibold text-[var(--color-text-primary)]", compact && "text-[10px]")}>
                    {rec.title}
                  </span>
                  <span
                    className={cn(
                      "text-[9px] font-medium px-1.5 py-0 rounded-full border capitalize",
                      PRIORITY_STYLES[rec.priority]
                    )}
                  >
                    {rec.priority}
                  </span>
                </div>

                {!compact && (
                  <>
                    <p className="text-[11px] text-[var(--color-text-secondary)] leading-snug mt-1">
                      {rec.rationale}
                    </p>
                    <div className="flex items-center gap-3 mt-1.5">
                      <span className="text-[10px] text-[var(--color-text-tertiary)]">
                        {EFFORT_LABELS[rec.estimatedEffort]}
                      </span>
                      <span className="text-[10px] text-[var(--color-success)] truncate">
                        {rec.expectedImpact}
                      </span>
                    </div>
                  </>
                )}

                {compact && (
                  <p className="text-[10px] text-[var(--color-text-tertiary)] leading-snug mt-0.5 line-clamp-2">
                    {rec.rationale}
                  </p>
                )}
              </div>
            </div>
          </motion.li>
        );
      })}
    </ul>
  );
}
