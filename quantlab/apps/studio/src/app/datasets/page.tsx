"use client";

import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Database } from "lucide-react";
import { datasetService } from "@/lib/mock/services";
import {
  Card,
  StatusBadge,
  Badge,
  EmptyState,
  ErrorState,
  Skeleton,
} from "@/components/design-system";
import { formatDate, formatBytes, formatRows } from "@/lib/utils";

export default function DatasetsPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["datasets"],
    queryFn: () => datasetService.list(),
  });

  return (
    <div className="p-6 space-y-6 max-w-[1400px] mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-[var(--color-text-primary)] tracking-tight">
          Datasets
        </h2>
        <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
          {data ? `${data.total} registered datasets` : "Loading…"}
        </p>
      </div>

      {error ? (
        <ErrorState onRetry={() => refetch()} />
      ) : isLoading ? (
        <div className="space-y-3">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-1)] p-4">
              <Skeleton className="h-4 w-1/2 mb-2" />
              <Skeleton className="h-3 w-3/4" />
            </div>
          ))}
        </div>
      ) : data?.data.length === 0 ? (
        <EmptyState
          icon={<Database size={40} />}
          title="No datasets registered"
          description="Register research datasets for use in experiments."
        />
      ) : (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="space-y-3"
        >
          {data?.data.map((ds, i) => (
            <motion.div
              key={ds.id}
              initial={{ opacity: 0, x: -8 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <Card hover padding="none">
                <div className="flex items-start gap-4 p-4">
                  {/* Icon */}
                  <div className="h-10 w-10 rounded-[var(--radius-md)] bg-[var(--color-brand-500)]/10 flex items-center justify-center shrink-0">
                    <Database size={18} className="text-[var(--color-brand-400)]" />
                  </div>

                  {/* Main info */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">
                        {ds.name}
                      </h3>
                      <StatusBadge status={ds.status} />
                      <span className="text-[11px] font-mono text-[var(--color-text-disabled)]">
                        {ds.id}
                      </span>
                    </div>
                    <p className="text-xs text-[var(--color-text-secondary)] mt-1 line-clamp-1">
                      {ds.description}
                    </p>
                    <div className="flex items-center gap-4 mt-2 flex-wrap">
                      <span className="text-[11px] text-[var(--color-text-tertiary)]">
                        {ds.source}
                      </span>
                      <span className="text-[11px] text-[var(--color-text-tertiary)] font-mono">
                        {ds.format}
                      </span>
                      <span className="text-[11px] text-[var(--color-text-tertiary)]">
                        {formatDate(ds.startDate)} – {formatDate(ds.endDate)}
                      </span>
                      <div className="flex flex-wrap gap-1">
                        {ds.tags.slice(0, 3).map((tag) => (
                          <Badge key={tag} variant="outline" className="text-[9px] py-0 px-1">
                            {tag}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Stats */}
                  <div className="hidden md:flex flex-col items-end gap-1 shrink-0 text-right">
                    <div className="text-sm font-bold tabular-nums text-[var(--color-text-primary)]">
                      {formatRows(ds.rows)} rows
                    </div>
                    <div className="text-xs text-[var(--color-text-tertiary)]">
                      {ds.columns} cols
                    </div>
                    <div className="text-xs text-[var(--color-text-tertiary)]">
                      {formatBytes(ds.sizeBytes)}
                    </div>
                  </div>
                </div>
              </Card>
            </motion.div>
          ))}
        </motion.div>
      )}
    </div>
  );
}
