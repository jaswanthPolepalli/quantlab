"use client";

import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { BarChart2, Eye } from "lucide-react";
import { reportService } from "@/lib/mock/services";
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
import { formatDate, formatRelativeTime } from "@/lib/utils";

export default function ReportsPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["reports"],
    queryFn: () => reportService.list(),
  });

  return (
    <div className="p-6 space-y-6 max-w-[1400px] mx-auto">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-[var(--color-text-primary)] tracking-tight">
            Reports
          </h2>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
            {data ? `${data.total} reports` : "Loading…"}
          </p>
        </div>
        <Button variant="primary" size="md">
          <BarChart2 size={14} />
          New Report
        </Button>
      </div>

      {error ? (
        <ErrorState onRetry={() => refetch()} />
      ) : isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Array.from({ length: 4 }).map((_, i) => <SkeletonCard key={i} />)}
        </div>
      ) : data?.data.length === 0 ? (
        <EmptyState
          icon={<BarChart2 size={40} />}
          title="No reports yet"
          description="Research reports summarise completed experiments and validated findings."
        />
      ) : (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="grid grid-cols-1 md:grid-cols-2 gap-4"
        >
          {data?.data.map((rpt, i) => (
            <motion.div
              key={rpt.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <Card hover padding="none" className="h-full flex flex-col">
                <div className="p-4 flex-1 space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[11px] font-mono text-[var(--color-text-tertiary)]">
                      {rpt.id}
                    </span>
                    <div className="flex items-center gap-2">
                      <StatusBadge status={rpt.status} />
                    </div>
                  </div>

                  <h3 className="text-sm font-semibold text-[var(--color-text-primary)] leading-snug">
                    {rpt.title}
                  </h3>

                  <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed line-clamp-2">
                    {rpt.summary}
                  </p>

                  <div className="flex flex-wrap gap-1.5">
                    {rpt.tags.map((tag) => (
                      <Badge key={tag} variant="outline" className="text-[10px] py-0 px-1.5">
                        {tag}
                      </Badge>
                    ))}
                  </div>

                  {rpt.publishedAt && (
                    <div className="text-[11px] text-[var(--color-text-tertiary)]">
                      Published {formatDate(rpt.publishedAt)}
                    </div>
                  )}
                </div>

                <div className="border-t border-[var(--color-border-subtle)] px-4 py-2.5 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Avatar name={rpt.author.name} size="xs" />
                    <span className="text-[11px] text-[var(--color-text-tertiary)]">
                      {rpt.author.name.split(" ")[0]}
                    </span>
                  </div>
                  <div className="flex items-center gap-3">
                    {rpt.views > 0 && (
                      <span className="flex items-center gap-1 text-[10px] text-[var(--color-text-disabled)]">
                        <Eye size={10} />
                        {rpt.views}
                      </span>
                    )}
                    <span className="text-[10px] text-[var(--color-text-disabled)]">
                      {formatRelativeTime(rpt.updatedAt)}
                    </span>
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
