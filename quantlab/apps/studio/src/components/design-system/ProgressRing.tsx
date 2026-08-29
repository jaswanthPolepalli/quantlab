import { cn } from "@/lib/utils";
import { useId } from "react";

interface ProgressRingProps {
  value: number; // 0 to 1
  size?: number;
  strokeWidth?: number;
  className?: string;
  label?: string;
  /** Accessible label for screen readers, e.g. "Overall confidence: 72%" */
  accessibleLabel?: string;
  color?: string;
}

export function ProgressRing({
  value,
  size = 64,
  strokeWidth = 5,
  className,
  label,
  accessibleLabel,
  color = "var(--color-brand-400)",
}: ProgressRingProps) {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - Math.min(1, Math.max(0, value)));
  const pct = Math.round(Math.min(1, Math.max(0, value)) * 100);
  const srLabel = accessibleLabel ?? `Progress: ${pct}%`;

  return (
    <div
      className={cn("relative inline-flex items-center justify-center", className)}
      role="meter"
      aria-valuenow={pct}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-label={srLabel}
    >
      <svg width={size} height={size} className="-rotate-90" aria-hidden="true">
        {/* Track */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="var(--color-border)"
          strokeWidth={strokeWidth}
        />
        {/* Progress */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ transition: "stroke-dashoffset 0.6s ease" }}
        />
      </svg>
      {label && (
        <span
          className="absolute text-[11px] font-semibold tabular-nums text-[var(--color-text-primary)]"
          aria-hidden="true"
        >
          {label}
        </span>
      )}
    </div>
  );
}
