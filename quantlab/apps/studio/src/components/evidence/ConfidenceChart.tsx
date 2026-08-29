"use client";

import {
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  Legend,
} from "recharts";
import { cn } from "@/lib/utils";
import type { ConfidencePoint } from "@/types/evidence";
import { formatDate } from "@/lib/utils";

// ── Confidence over time ──────────────────────────────────────────────────────

interface ConfidenceTrendChartProps {
  data: ConfidencePoint[];
  className?: string;
  height?: number;
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null;
  const point = payload[0]?.payload as ConfidencePoint;
  return (
    <div className="rounded-lg border border-[var(--color-border)] bg-[var(--color-surface-2)] p-2.5 shadow-[var(--shadow-panel)] text-xs">
      <div className="font-mono text-[var(--color-text-tertiary)] mb-1">{label}</div>
      <div className="font-semibold text-[var(--color-text-primary)]">
        Confidence: {Math.round((payload[0]?.value as number) * 100)}%
      </div>
      {point.event && (
        <div className="mt-1 text-[var(--color-brand-400)]">⬡ {point.event}</div>
      )}
    </div>
  );
}

export function ConfidenceTrendChart({ data, className, height = 180 }: ConfidenceTrendChartProps) {
  if (!data || data.length === 0) return null;

  return (
    <div className={cn("w-full", className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: -20 }}>
          <defs>
            <linearGradient id="confGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="oklch(0.64 0.20 250)" stopOpacity={0.3} />
              <stop offset="95%" stopColor="oklch(0.64 0.20 250)" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" />
          <XAxis
            dataKey="date"
            tick={{ fontSize: 10, fill: "var(--color-text-disabled)" }}
            tickLine={false}
            axisLine={false}
          />
          <YAxis
            domain={[0, 1]}
            tickFormatter={(v) => `${Math.round(v * 100)}%`}
            tick={{ fontSize: 10, fill: "var(--color-text-disabled)" }}
            tickLine={false}
            axisLine={false}
          />
          <Tooltip content={<CustomTooltip />} />
          <ReferenceLine y={0.8} stroke="var(--color-success)" strokeDasharray="3 3" strokeWidth={1} />
          <ReferenceLine y={0.6} stroke="var(--color-warning)" strokeDasharray="3 3" strokeWidth={1} />
          {/* Event markers */}
          {data.filter((d) => d.event).map((d, i) => (
            <ReferenceLine key={i} x={d.date} stroke="var(--color-brand-400)" strokeDasharray="2 2" strokeWidth={1} />
          ))}
          <Area
            type="monotone"
            dataKey="confidence"
            stroke="oklch(0.64 0.20 250)"
            strokeWidth={2}
            fill="url(#confGrad)"
            dot={(props: any) => {
              const pt = props.payload as ConfidencePoint;
              if (!pt.event) return <g key={props.key} />;
              return (
                <circle
                  key={props.key}
                  cx={props.cx}
                  cy={props.cy}
                  r={4}
                  fill="var(--color-brand-400)"
                  stroke="var(--color-surface-2)"
                  strokeWidth={2}
                />
              );
            }}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

// ── Evidence Growth Chart ─────────────────────────────────────────────────────

interface GrowthPoint {
  month: string;
  count: number;
  cumulative: number;
}

interface EvidenceGrowthChartProps {
  data: GrowthPoint[];
  className?: string;
  height?: number;
}

export function EvidenceGrowthChart({ data, className, height = 200 }: EvidenceGrowthChartProps) {
  return (
    <div className={cn("w-full", className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: -20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" vertical={false} />
          <XAxis
            dataKey="month"
            tick={{ fontSize: 9, fill: "var(--color-text-disabled)" }}
            tickLine={false}
            axisLine={false}
          />
          <YAxis
            tick={{ fontSize: 10, fill: "var(--color-text-disabled)" }}
            tickLine={false}
            axisLine={false}
          />
          <Tooltip
            contentStyle={{
              background: "var(--color-surface-2)",
              border: "1px solid var(--color-border)",
              borderRadius: "8px",
              fontSize: "11px",
            }}
          />
          <Bar dataKey="count" fill="oklch(0.64 0.20 250)" radius={[3, 3, 0, 0]} name="New" />
          <Line type="monotone" dataKey="cumulative" stroke="var(--color-success)" strokeWidth={2} dot={false} name="Total" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

// ── Type Distribution Pie ─────────────────────────────────────────────────────

const TYPE_COLORS: Record<string, string> = {
  statistical: "oklch(0.62 0.18 240)",
  quantitative: "oklch(0.64 0.20 250)",
  computational: "oklch(0.65 0.18 150)",
  observational: "oklch(0.72 0.18 70)",
  qualitative: "oklch(0.65 0.15 300)",
};

interface TypeDistPoint {
  type: string;
  count: number;
  pct: number;
}

interface EvidenceTypeChartProps {
  data: TypeDistPoint[];
  className?: string;
  height?: number;
}

export function EvidenceTypeChart({ data, className, height = 180 }: EvidenceTypeChartProps) {
  return (
    <div className={cn("w-full flex items-center", className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            dataKey="count"
            nameKey="type"
            cx="40%"
            cy="50%"
            innerRadius="55%"
            outerRadius="75%"
            paddingAngle={3}
          >
            {data.map((entry) => (
              <Cell key={entry.type} fill={TYPE_COLORS[entry.type] ?? "var(--color-text-disabled)"} />
            ))}
          </Pie>
          <Legend
            layout="vertical"
            align="right"
            verticalAlign="middle"
            iconType="circle"
            iconSize={8}
            formatter={(value: string) => (
              <span style={{ fontSize: 11, color: "var(--color-text-secondary)" }}>{value}</span>
            )}
          />
          <Tooltip
            contentStyle={{
              background: "var(--color-surface-2)",
              border: "1px solid var(--color-border)",
              borderRadius: "8px",
              fontSize: "11px",
            }}
            formatter={(value: number, name: string, props: any) => [
              `${value} (${props.payload.pct}%)`,
              name,
            ]}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

// ── Validation Outcome Bar ────────────────────────────────────────────────────

const VALIDATION_COLORS: Record<string, string> = {
  passed: "oklch(0.65 0.18 150)",
  conditionally_passed: "oklch(0.72 0.18 70)",
  in_review: "oklch(0.62 0.18 240)",
  pending: "var(--color-text-disabled)",
  failed: "oklch(0.60 0.22 20)",
};

interface ValidationOutcomePoint {
  status: string;
  count: number;
  pct: number;
}

interface ValidationOutcomeChartProps {
  data: ValidationOutcomePoint[];
  className?: string;
  height?: number;
}

export function ValidationOutcomeChart({ data, className, height = 160 }: ValidationOutcomeChartProps) {
  return (
    <div className={cn("w-full", className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 0, right: 40, bottom: 0, left: 80 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" horizontal={false} />
          <XAxis
            type="number"
            tick={{ fontSize: 10, fill: "var(--color-text-disabled)" }}
            tickLine={false}
            axisLine={false}
          />
          <YAxis
            type="category"
            dataKey="status"
            tick={{ fontSize: 10, fill: "var(--color-text-secondary)" }}
            tickLine={false}
            axisLine={false}
            width={80}
            tickFormatter={(v: string) => v.replace("_", " ")}
          />
          <Tooltip
            contentStyle={{
              background: "var(--color-surface-2)",
              border: "1px solid var(--color-border)",
              borderRadius: "8px",
              fontSize: "11px",
            }}
            formatter={(value: number, _: string, props: any) => [
              `${value} records (${props.payload.pct}%)`,
              "Count",
            ]}
          />
          <Bar dataKey="count" radius={[0, 3, 3, 0]}>
            {data.map((entry) => (
              <Cell key={entry.status} fill={VALIDATION_COLORS[entry.status] ?? "var(--color-text-disabled)"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

// ── Multi-Evidence Confidence Comparison Line Chart ───────────────────────────

interface MultiConfidenceChartProps {
  datasets: Array<{ id: string; label: string; data: ConfidencePoint[] }>;
  className?: string;
  height?: number;
}

const COMPARISON_COLORS = [
  "oklch(0.64 0.20 250)",
  "oklch(0.65 0.18 150)",
  "oklch(0.72 0.18 70)",
  "oklch(0.62 0.18 240)",
];

export function MultiConfidenceChart({ datasets, className, height = 200 }: MultiConfidenceChartProps) {
  // Merge dates from all datasets
  const allDates = [...new Set(datasets.flatMap((d) => d.data.map((p) => p.date)))].sort();
  const merged = allDates.map((date) => {
    const row: Record<string, string | number> = { date };
    datasets.forEach((ds) => {
      const point = ds.data.find((p) => p.date === date);
      row[ds.id] = point?.confidence ?? NaN;
    });
    return row;
  });

  return (
    <div className={cn("w-full", className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={merged} margin={{ top: 8, right: 8, bottom: 0, left: -20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" />
          <XAxis dataKey="date" tick={{ fontSize: 10, fill: "var(--color-text-disabled)" }} tickLine={false} axisLine={false} />
          <YAxis domain={[0, 1]} tickFormatter={(v) => `${Math.round(v * 100)}%`} tick={{ fontSize: 10, fill: "var(--color-text-disabled)" }} tickLine={false} axisLine={false} />
          <Tooltip
            contentStyle={{ background: "var(--color-surface-2)", border: "1px solid var(--color-border)", borderRadius: "8px", fontSize: "11px" }}
            formatter={(value: number) => [`${Math.round(value * 100)}%`, undefined]}
          />
          <Legend formatter={(v: string) => <span style={{ fontSize: 10, color: "var(--color-text-secondary)" }}>{datasets.find((d) => d.id === v)?.label ?? v}</span>} />
          <ReferenceLine y={0.8} stroke="var(--color-success)" strokeDasharray="3 3" strokeWidth={1} />
          {datasets.map((ds, i) => (
            <Line
              key={ds.id}
              type="monotone"
              dataKey={ds.id}
              stroke={COMPARISON_COLORS[i % COMPARISON_COLORS.length]}
              strokeWidth={2}
              dot={false}
              connectNulls
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
