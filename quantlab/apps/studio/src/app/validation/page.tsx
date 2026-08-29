"use client";

import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ShieldCheck, CheckCircle, Clock } from "lucide-react";
import { validationService } from "@/lib/mock/services";
import {
  Card,
  StatusBadge,
  Badge,
  Avatar,
  EmptyState,
  ErrorState,
  SkeletonCard,
} from "@/components/design-system";
import { formatRelativeTime, cn } from "@/lib/utils";

export default function ValidationPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["validations"],
    queryFn: () => validationService.list(),
  });

  return (
    <div className="p-6 space-y-6 max-w-[1400px] mx-auto">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-[var(--color-text-primary)] tracking-tight">
            Validation
          </h2>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
            {data ? `${data.total} validation records` : "Loading…"}
          </p>
        </div>
      </div>

      {error ? (
        <ErrorState onRetry={() => refetch()} />
      ) : isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Array.from({ length: 4 }).map((_, i) => <SkeletonCard key={i} />)}
        </div>
      ) : data?.data.length === 0 ? (
        <EmptyState
          icon={<ShieldCheck size={40} />}
          title="No validations yet"
          description="Validations are peer reviews assigned to completed experiments."
        />
      ) : (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="grid grid-cols-1 md:grid-cols-2 gap-4"
        >
          {data?.data.map((val, i) => (
            <motion.div
              key={val.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.04 }}
            >
              <Card hover padding="none" className="h-full flex flex-col">
                <div className="p-4 flex-1 space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[11px] font-mono text-[var(--color-text-tertiary)]">
                      {val.id}
                    </span>
                    <div className="flex items-center gap-2">
                      {val.score !== undefined && (
                        <span
                          className={cn(
                            "text-xs font-bold tabular-nums",
                            val.score >= 85
                              ? "text-[var(--color-success)]"
                              : val.score >= 70
                              ? "text-[var(--color-warning)]"
                              : "text-[var(--color-error)]"
                          )}
                        >
                          {val.score}/100
                        </span>
                      )}
                      <StatusBadge status={val.status} />
                    </div>
                  </div>

                  <h3 className="text-sm font-semibold text-[var(--color-text-primary)] leading-snug">
                    {val.title}
                  </h3>

                  <div className="text-[11px] text-[var(--color-text-tertiary)] flex items-center gap-1">
                    <span className="font-mono">{val.experimentId}</span>
                  </div>

                  {val.findings.length > 0 && (
                    <div className="space-y-1.5">
                      <p className="text-[10px] font-semibold uppercase tracking-widest text-[var(--color-text-disabled)]">
                        Findings
                      </p>
                      <ul className="space-y-1">
                        {val.findings.slice(0, 3).map((f, fi) => (
                          <li
                            key={fi}
                            className="flex items-start gap-1.5 text-[11px] text-[var(--color-text-secondary)]"
                          >
                            <CheckCircle
                              size={11}
                              className="shrink-0 mt-0.5 text-[var(--color-success)]"
                            />
                            {f}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {val.recommendations.length > 0 && (
                    <div className="space-y-1.5">
                      <p className="text-[10px] font-semibold uppercase tracking-widest text-[var(--color-text-disabled)]">
                        Recommendations
                      </p>
                      <ul className="space-y-1">
                        {val.recommendations.slice(0, 2).map((r, ri) => (
                          <li
                            key={ri}
                            className="flex items-start gap-1.5 text-[11px] text-[var(--color-text-secondary)]"
                          >
                            <Clock
                              size={11}
                              className="shrink-0 mt-0.5 text-[var(--color-warning)]"
                            />
                            {r}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>

                <div className="border-t border-[var(--color-border-subtle)] px-4 py-2.5 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Avatar name={val.reviewer.name} size="xs" />
                    <span className="text-[11px] text-[var(--color-text-tertiary)]">
                      {val.reviewer.name.split(" ")[0]}
                    </span>
                  </div>
                  <span className="text-[10px] text-[var(--color-text-disabled)]">
                    {formatRelativeTime(val.updatedAt)}
                  </span>
                </div>
              </Card>
            </motion.div>
          ))}
        </motion.div>
      )}
    </div>
  );
}
