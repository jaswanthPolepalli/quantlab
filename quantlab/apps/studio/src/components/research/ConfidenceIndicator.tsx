"use client";

import { cn } from "@/lib/utils";
import { ProgressRing } from "@/components/design-system";

interface ConfidenceIndicatorProps {
  score: number; // 0–1
  factors?: { label: string; weight: number; score: number }[];
  size?: "sm" | "md" | "lg";
  showFactors?: boolean;
  className?: string;
}

function getConfidenceColor(score: number): string {
  if (score >= 0.85) return "var(--color-success)";
  if (score >= 0.70) return "var(--color-warning)";
  return "var(--color-error)";
}

function getConfidenceLabel(score: number): string {
  if (score >= 0.9) return "Very High";
  if (score >= 0.8) return "High";
  if (score >= 0.7) return "Moderate";
  if (score >= 0.5) return "Low";
  return "Very Low";
}

const SIZE_MAP = {
  sm: { ring: 40, stroke: 4, text: "text-[10px]" },
  md: { ring: 56, stroke: 5, text: "text-xs" },
  lg: { ring: 72, stroke: 6, text: "text-sm" },
};

export function ConfidenceIndicator({
  score,
  factors,
  size = "md",
  showFactors = false,
  className,
}: ConfidenceIndicatorProps) {
  const { ring, stroke, text } = SIZE_MAP[size];
  const color = getConfidenceColor(score);
  const label = getConfidenceLabel(score);
  const pct = Math.round(score * 100);

  return (
    <div className={cn("flex flex-col gap-3", className)}>
      <div className="flex items-center gap-3">
        <ProgressRing
          value={score}
          size={ring}
          strokeWidth={stroke}
          color={color}
          label={`${pct}%`}
        />
        <div>
          <p className={cn("font-semibold tabular-nums", text)} style={{ color }}>
            {pct}% Confidence
          </p>
          <p className="text-xs text-[var(--color-text-tertiary)]">{label}</p>
        </div>
      </div>

      {showFactors && factors && factors.length > 0 && (
        <div className="space-y-2">
          {factors.map((f) => {
            const fColor = getConfidenceColor(f.score);
            const fPct = Math.round(f.score * 100);
            return (
              <div key={f.label} className="space-y-1">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] text-[var(--color-text-secondary)]">
                    {f.label}
                  </span>
                  <span className="text-[11px] tabular-nums" style={{ color: fColor }}>
                    {fPct}%
                  </span>
                </div>
                <div className="h-1 rounded-full bg-[var(--color-border)]">
                  <div
                    className="h-full rounded-full transition-all duration-700"
                    style={{ width: `${fPct}%`, background: fColor }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
