"use client";

import { cn } from "@/lib/utils";
import { ProgressRing } from "@/components/design-system/ProgressRing";

interface ConfidenceIndicatorProps {
  value: number; // 0–1
  size?: "sm" | "md" | "lg";
  showLabel?: boolean;
  showBar?: boolean;
  className?: string;
}

function confidenceColor(v: number): string {
  if (v >= 0.85) return "oklch(0.65 0.18 150)";
  if (v >= 0.70) return "oklch(0.72 0.18 70)";
  return "oklch(0.60 0.22 20)";
}

function confidenceLabel(v: number): string {
  if (v >= 0.90) return "Very High";
  if (v >= 0.80) return "High";
  if (v >= 0.70) return "Moderate";
  if (v >= 0.60) return "Low";
  return "Very Low";
}

export function ConfidenceIndicator({
  value,
  size = "md",
  showLabel = false,
  showBar = false,
  className,
}: ConfidenceIndicatorProps) {
  const ringSize = size === "sm" ? 36 : size === "lg" ? 64 : 48;
  const strokeWidth = size === "sm" ? 3 : 4;
  const color = confidenceColor(value);
  const pct = Math.round(value * 100);

  if (showBar) {
    return (
      <div className={cn("space-y-1", className)}>
        <div className="flex items-center justify-between">
          <span className="text-xs text-[var(--color-text-tertiary)]">Confidence</span>
          <span className="text-xs font-semibold tabular-nums" style={{ color }}>
            {pct}%
          </span>
        </div>
        <div className="h-1.5 w-full rounded-full bg-[var(--color-surface-3)] overflow-hidden">
          <div
            className="h-full rounded-full transition-all duration-700"
            style={{ width: `${pct}%`, backgroundColor: color }}
          />
        </div>
        {showLabel && (
          <span className="text-[10px] text-[var(--color-text-disabled)]">
            {confidenceLabel(value)}
          </span>
        )}
      </div>
    );
  }

  return (
    <div className={cn("flex flex-col items-center gap-1", className)}>
      <ProgressRing
        value={value}
        size={ringSize}
        strokeWidth={strokeWidth}
        label={`${pct}%`}
        color={color}
      />
      {showLabel && (
        <span className="text-[10px] text-[var(--color-text-disabled)]">
          {confidenceLabel(value)}
        </span>
      )}
    </div>
  );
}

// Compact inline badge
export function ConfidenceBadge({ value, className }: { value: number; className?: string }) {
  const color = confidenceColor(value);
  const pct = Math.round(value * 100);
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold tabular-nums border",
        className
      )}
      style={{
        color,
        borderColor: color + "40",
        backgroundColor: color + "15",
      }}
      title={`Confidence: ${pct}% — ${confidenceLabel(value)}`}
    >
      <span className="h-1.5 w-1.5 rounded-full" style={{ backgroundColor: color }} />
      {pct}%
    </span>
  );
}
