"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
  Area,
  AreaChart,
} from "recharts";
import { format } from "date-fns";
import { cn } from "@/lib/utils";
import type { ConfidencePoint } from "@/types/knowledge";

interface ConfidenceTimelineProps {
  data: ConfidencePoint[];
  compact?: boolean;
  height?: number;
  className?: string;
  showMilestones?: boolean;
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null;
  const pt: ConfidencePoint = payload[0]?.payload;
  return (
    <div
      className="rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)] px-3 py-2 text-[11px] shadow-[var(--shadow-panel)]"
      role="tooltip"
    >
      <div className="font-semibold text-[var(--color-text-primary)] mb-1">
        {pt.event ?? format(new Date(pt.date), "MMM d, yyyy")}
      </div>
      <div className="text-[var(--color-brand-300)] tabular-nums font-semibold">
        Confidence: {(pt.confidence * 100).toFixed(0)}%
      </div>
      {pt.event && (
        <div className="text-[var(--color-text-tertiary)] mt-0.5">
          {format(new Date(pt.date), "MMM d, yyyy")}
        </div>
      )}
    </div>
  );
}

export function ConfidenceTimeline({
  data,
  compact = false,
  height,
  className,
  showMilestones = true,
}: ConfidenceTimelineProps) {
  if (!data || data.length === 0) {
    return (
      <div className={cn("flex items-center justify-center text-[11px] text-[var(--color-text-disabled)]", compact ? "h-16" : "h-32", className)}>
        No confidence history
      </div>
    );
  }

  const chartHeight = height ?? (compact ? 80 : 180);
  const milestones = data.filter((d) => d.event);

  const formatted = data.map((d) => ({
    ...d,
    dateLabel: format(new Date(d.date), compact ? "MMM" : "MMM d"),
    pct: +(d.confidence * 100).toFixed(1),
  }));

  return (
    <div className={cn("w-full", className)} aria-label="Confidence evolution chart" role="img">
      <ResponsiveContainer width="100%" height={chartHeight}>
        <AreaChart data={formatted} margin={{ top: 4, right: 4, left: compact ? -20 : -8, bottom: 0 }}>
          <defs>
            <linearGradient id="confidenceGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="var(--color-brand-400)" stopOpacity={0.25} />
              <stop offset="95%" stopColor="var(--color-brand-400)" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" vertical={false} />
          <XAxis
            dataKey="dateLabel"
            tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }}
            axisLine={false}
            tickLine={false}
            tickFormatter={(v) => `${v}%`}
          />
          <Tooltip content={<CustomTooltip />} />
          {/* Threshold lines */}
          {!compact && (
            <>
              <ReferenceLine y={85} stroke="var(--color-success)" strokeDasharray="4 3" strokeOpacity={0.5}
                label={{ value: "High", position: "right", fontSize: 9, fill: "var(--color-success)" }} />
              <ReferenceLine y={65} stroke="var(--color-warning)" strokeDasharray="4 3" strokeOpacity={0.4}
                label={{ value: "Med", position: "right", fontSize: 9, fill: "var(--color-warning)" }} />
            </>
          )}
          {/* Milestone reference lines */}
          {showMilestones && !compact && milestones.map((m, i) => (
            <ReferenceLine
              key={i}
              x={format(new Date(m.date), "MMM d")}
              stroke="var(--color-text-tertiary)"
              strokeDasharray="2 2"
              strokeOpacity={0.5}
            />
          ))}
          <Area
            type="monotone"
            dataKey="pct"
            stroke="var(--color-brand-400)"
            strokeWidth={2}
            fill="url(#confidenceGrad)"
            dot={(props: any) => {
              const pt = formatted[props.index];
              if (!pt?.event) return <g key={props.key} />;
              return (
                <circle
                  key={props.key}
                  cx={props.cx}
                  cy={props.cy}
                  r={4}
                  fill="var(--color-brand-400)"
                  stroke="var(--color-surface-1)"
                  strokeWidth={2}
                />
              );
            }}
            activeDot={{ r: 5, fill: "var(--color-brand-400)", strokeWidth: 0 }}
          />
        </AreaChart>
      </ResponsiveContainer>

      {/* Milestone legend */}
      {showMilestones && !compact && milestones.length > 0 && (
        <ul className="mt-2 space-y-1" aria-label="Confidence milestones">
          {milestones.map((m, i) => (
            <li key={i} className="flex items-center gap-2 text-[10px] text-[var(--color-text-tertiary)]">
              <span className="h-1.5 w-1.5 rounded-full bg-[var(--color-brand-400)] shrink-0" />
              <span className="font-medium">{format(new Date(m.date), "MMM d")}</span>
              <span>{m.event}</span>
              <span className={cn("ml-auto font-medium tabular-nums", m.confidence >= 0.65 ? "text-[var(--color-success)]" : "text-[var(--color-warning)]")}>
                {(m.confidence * 100).toFixed(0)}%
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
