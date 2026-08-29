import { cn } from "@/lib/utils";
import type { ReactNode } from "react";

interface MetricCardProps {
  label: string;
  value: string | number;
  subValue?: string;
  trend?: number | undefined; // positive = good, negative = bad
  icon?: ReactNode;
  className?: string;
  isLoading?: boolean;
}

export function MetricCard({
  label,
  value,
  subValue,
  trend,
  icon,
  className,
  isLoading = false,
}: MetricCardProps) {
  const trendPositive = trend !== undefined && trend >= 0;
  const trendNegative = trend !== undefined && trend < 0;

  if (isLoading) {
    return (
      <div
        className={cn(
          "rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-1)] p-5 animate-pulse",
          className
        )}
      >
        <div className="h-3 w-20 rounded bg-[var(--color-surface-3)]" />
        <div className="mt-3 h-8 w-16 rounded bg-[var(--color-surface-3)]" />
      </div>
    );
  }

  return (
    <div
      className={cn(
        "rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-1)] p-5",
        "transition-all duration-200 hover:bg-[var(--color-surface-2)]",
        className
      )}
    >
      <div className="flex items-start justify-between">
        <span className="text-xs font-medium text-[var(--color-text-tertiary)] uppercase tracking-widest">
          {label}
        </span>
        {icon && (
          <span className="text-[var(--color-text-tertiary)] opacity-60">{icon}</span>
        )}
      </div>

      <div className="mt-2 flex items-end gap-2">
        <span className="text-3xl font-bold tabular-nums text-[var(--color-text-primary)] leading-none">
          {value}
        </span>
        {trend !== undefined && (
          <span
            className={cn(
              "text-xs font-medium mb-0.5",
              trendPositive && "text-[var(--color-success)]",
              trendNegative && "text-[var(--color-error)]"
            )}
          >
            {trendPositive ? "↑" : "↓"}{" "}
            {Math.abs(trend).toFixed(1)}%
          </span>
        )}
      </div>

      {subValue && (
        <p className="mt-1 text-xs text-[var(--color-text-tertiary)]">
          {subValue}
        </p>
      )}
    </div>
  );
}
