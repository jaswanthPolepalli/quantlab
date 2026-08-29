"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { ExternalLink, TrendingUp, TrendingDown } from "lucide-react";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  StatusBadge,
  Badge,
  Avatar,
  SkeletonCard,
} from "@/components/design-system";
import { experimentService } from "@/lib/mock/services";
import { formatRelativeTime, formatPercent, formatNumber } from "@/lib/utils";
import { cn } from "@/lib/utils";

export function RecentExperiments() {
  const { data, isLoading } = useQuery({
    queryKey: ["recent-experiments"],
    queryFn: () => experimentService.getRecent(5),
  });

  return (
    <Card padding="none">
      <div className="p-4">
        <CardHeader className="border-none pb-0">
          <CardTitle>Recent Experiments</CardTitle>
          <Link
            href="/experiments"
            className="flex items-center gap-1 text-[11px] text-[var(--color-brand-400)] hover:text-[var(--color-brand-300)] transition-colors"
          >
            View all
            <ExternalLink size={11} />
          </Link>
        </CardHeader>
      </div>

      <div className="divide-y divide-[var(--color-border-subtle)]">
        {isLoading
          ? Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="px-4 py-3">
                <SkeletonCard className="border-none bg-transparent p-0 shadow-none" />
              </div>
            ))
          : data?.map((exp) => {
              const positive = (exp.metrics.sharpe ?? 0) >= 1;
              const neutral = !exp.metrics.sharpe;
              return (
                <div
                  key={exp.id}
                  className="flex items-start gap-3 px-4 py-3 hover:bg-[var(--color-surface-2)] transition-colors group"
                >
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="text-[11px] font-mono font-medium text-[var(--color-text-tertiary)]">
                        {exp.id}
                      </span>
                      <StatusBadge status={exp.status} />
                    </div>
                    <p className="text-xs font-medium text-[var(--color-text-primary)] mt-0.5 leading-snug">
                      {exp.title}
                    </p>
                    <div className="flex items-center gap-3 mt-1.5 flex-wrap">
                      {exp.metrics.sharpe !== undefined && (
                        <span
                          className={cn(
                            "flex items-center gap-0.5 text-[11px] font-semibold tabular-nums",
                            positive ? "text-[var(--color-success)]" : "text-[var(--color-error)]"
                          )}
                        >
                          {positive ? (
                            <TrendingUp size={11} />
                          ) : (
                            <TrendingDown size={11} />
                          )}
                          SR {formatNumber(exp.metrics.sharpe, 2)}
                        </span>
                      )}
                      {exp.metrics.returns !== undefined && (
                        <span className="text-[11px] text-[var(--color-text-tertiary)] tabular-nums">
                          {formatPercent(exp.metrics.returns)} ret.
                        </span>
                      )}
                      {exp.metrics.maxDrawdown !== undefined && (
                        <span className="text-[11px] text-[var(--color-error)] tabular-nums">
                          {formatPercent(exp.metrics.maxDrawdown)} DD
                        </span>
                      )}
                      <span className="text-[10px] text-[var(--color-text-disabled)]">
                        {formatRelativeTime(exp.updatedAt)}
                      </span>
                    </div>
                    <div className="flex items-center gap-2 mt-1.5">
                      {exp.tags.slice(0, 3).map((tag) => (
                        <Badge key={tag} variant="outline" className="text-[10px] py-0 px-1.5">
                          {tag}
                        </Badge>
                      ))}
                    </div>
                  </div>
                  <Avatar name={exp.researcher.name} size="sm" />
                </div>
              );
            })}
      </div>
    </Card>
  );
}
