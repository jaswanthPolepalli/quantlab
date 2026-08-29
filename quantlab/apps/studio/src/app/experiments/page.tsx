"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { FlaskConical, TrendingUp, TrendingDown, Filter } from "lucide-react";
import { experimentService } from "@/lib/mock/services";
import {
  Card,
  StatusBadge,
  Badge,
  Avatar,
  EmptyState,
  ErrorState,
  SkeletonCard,
  Button,
} from "@/components/design-system";
import {
  formatRelativeTime,
  formatPercent,
  formatNumber,
  cn,
} from "@/lib/utils";
import type { ExperimentStatus } from "@/types";

const STATUS_FILTERS: { label: string; value: ExperimentStatus | "all" }[] = [
  { label: "All", value: "all" },
  { label: "Running", value: "running" },
  { label: "Completed", value: "completed" },
  { label: "Draft", value: "draft" },
  { label: "Failed", value: "failed" },
  { label: "Paused", value: "paused" },
];

export default function ExperimentsPage() {
  const [statusFilter, setStatusFilter] = useState<ExperimentStatus | "all">("all");

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["experiments"],
    queryFn: () => experimentService.list(),
  });

  const filtered =
    statusFilter === "all"
      ? (data?.data ?? [])
      : (data?.data ?? []).filter((e) => e.status === statusFilter);

  return (
    <div className="p-6 space-y-6 max-w-[1400px] mx-auto">
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-[var(--color-text-primary)] tracking-tight">
            Experiments
          </h2>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
            {data ? `${data.total} experiments total` : "Loading…"}
          </p>
        </div>
        <Button variant="primary" size="md">
          <FlaskConical size={14} />
          New Experiment
        </Button>
      </div>

      {/* Status filters */}
      <div className="flex items-center gap-2 flex-wrap">
        <Filter size={13} className="text-[var(--color-text-tertiary)]" />
        {STATUS_FILTERS.map((f) => (
          <button
            key={f.value}
            onClick={() => setStatusFilter(f.value)}
            className={cn(
              "inline-flex items-center rounded-full px-3 py-1 text-xs font-medium transition-colors",
              statusFilter === f.value
                ? "bg-[var(--color-brand-500)]/15 text-[var(--color-brand-300)] border border-[var(--color-brand-500)]/30"
                : "border border-[var(--color-border)] text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)] hover:bg-[var(--color-surface-2)]"
            )}
          >
            {f.label}
          </button>
        ))}
      </div>

      {/* Grid */}
      {error ? (
        <ErrorState onRetry={() => refetch()} />
      ) : isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <SkeletonCard key={i} />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState
          icon={<FlaskConical size={40} />}
          title="No experiments found"
          description="Try adjusting your filters or create a new experiment."
        />
      ) : (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4"
        >
          {filtered.map((exp, i) => {
            const sharpePositive = (exp.metrics.sharpe ?? 0) >= 1;
            return (
              <motion.div
                key={exp.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.04 }}
              >
                <Card hover padding="none" className="h-full flex flex-col">
                  <div className="p-4 flex-1 space-y-3">
                    {/* ID + status */}
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[11px] font-mono font-medium text-[var(--color-text-tertiary)]">
                        {exp.id}
                      </span>
                      <StatusBadge status={exp.status} />
                    </div>

                    {/* Title */}
                    <h3 className="text-sm font-semibold text-[var(--color-text-primary)] leading-snug">
                      {exp.title}
                    </h3>

                    {/* Description */}
                    <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed line-clamp-2">
                      {exp.description}
                    </p>

                    {/* Metrics grid */}
                    {Object.keys(exp.metrics).length > 0 && (
                      <div className="grid grid-cols-3 gap-2 rounded-[var(--radius-md)] bg-[var(--color-surface-2)] p-3">
                        {exp.metrics.sharpe !== undefined && (
                          <div>
                            <p className="text-[10px] text-[var(--color-text-disabled)] uppercase tracking-wide">
                              Sharpe
                            </p>
                            <p
                              className={cn(
                                "text-sm font-bold tabular-nums mt-0.5 flex items-center gap-0.5",
                                sharpePositive
                                  ? "text-[var(--color-success)]"
                                  : "text-[var(--color-error)]"
                              )}
                            >
                              {sharpePositive ? (
                                <TrendingUp size={11} />
                              ) : (
                                <TrendingDown size={11} />
                              )}
                              {formatNumber(exp.metrics.sharpe, 2)}
                            </p>
                          </div>
                        )}
                        {exp.metrics.returns !== undefined && (
                          <div>
                            <p className="text-[10px] text-[var(--color-text-disabled)] uppercase tracking-wide">
                              Return
                            </p>
                            <p className="text-sm font-bold tabular-nums text-[var(--color-text-primary)] mt-0.5">
                              {formatPercent(exp.metrics.returns)}
                            </p>
                          </div>
                        )}
                        {exp.metrics.maxDrawdown !== undefined && (
                          <div>
                            <p className="text-[10px] text-[var(--color-text-disabled)] uppercase tracking-wide">
                              Max DD
                            </p>
                            <p className="text-sm font-bold tabular-nums text-[var(--color-error)] mt-0.5">
                              {formatPercent(exp.metrics.maxDrawdown)}
                            </p>
                          </div>
                        )}
                      </div>
                    )}

                    {/* Tags */}
                    <div className="flex flex-wrap gap-1.5">
                      {exp.tags.slice(0, 4).map((tag) => (
                        <Badge key={tag} variant="outline" className="text-[10px] py-0 px-1.5">
                          {tag}
                        </Badge>
                      ))}
                    </div>
                  </div>

                  {/* Footer */}
                  <div className="border-t border-[var(--color-border-subtle)] px-4 py-2.5 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <Avatar name={exp.researcher.name} size="xs" />
                      <span className="text-[11px] text-[var(--color-text-tertiary)]">
                        {exp.researcher.name.split(" ")[0]}
                      </span>
                    </div>
                    <span className="text-[10px] text-[var(--color-text-disabled)] tabular-nums">
                      {formatRelativeTime(exp.updatedAt)}
                    </span>
                  </div>
                </Card>
              </motion.div>
            );
          })}
        </motion.div>
      )}
    </div>
  );
}
