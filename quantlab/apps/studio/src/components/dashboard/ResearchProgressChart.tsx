"use client";

import { useQuery } from "@tanstack/react-query";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { Card, CardHeader, CardTitle, CardContent, Skeleton } from "@/components/design-system";
import { ChartContainer } from "@/components/a11y/ChartContainer";
import { dashboardService } from "@/lib/mock/services";

export function ResearchProgressChart() {
  const { data, isLoading } = useQuery({
    queryKey: ["research-progress"],
    queryFn: dashboardService.getResearchProgress,
  });

  if (isLoading) {
    return (
      <Card padding="none">
        <div className="p-4">
          <Skeleton className="h-4 w-40 mb-4" />
          <Skeleton className="h-48 w-full" />
        </div>
      </Card>
    );
  }

  const chartData = data ?? [];

  const summaryParts = chartData.map(
    (d: any) =>
      `${d.month}: ${d.experiments ?? 0} experiments, ${d.evidence ?? 0} evidence, ${d.validations ?? 0} validations`
  );

  return (
    <Card padding="none">
      <div className="p-4">
        <CardHeader className="border-none pb-2">
          <CardTitle>Research Progress</CardTitle>
          <span className="text-xs text-[var(--color-text-tertiary)]">Last 6 months</span>
        </CardHeader>
        <CardContent className="pt-2">
          <ChartContainer
            label="Research Progress area chart – last 6 months"
            summary={`Area chart showing experiments, evidence, and validations over the last 6 months. ${summaryParts.join(". ")}.`}
            tableData={{
              columns: [
                { key: "month", label: "Month" },
                { key: "experiments", label: "Experiments" },
                { key: "evidence", label: "Evidence" },
                { key: "validations", label: "Validations" },
              ],
              rows: chartData,
            }}
          >
            <ResponsiveContainer width="100%" height={200}>
              <AreaChart data={chartData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="expGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="oklch(0.55 0.22 250)" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="oklch(0.55 0.22 250)" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="evGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="oklch(0.65 0.18 150)" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="oklch(0.65 0.18 150)" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="valGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="oklch(0.72 0.18 70)" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="oklch(0.72 0.18 70)" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="var(--color-border-subtle)"
                  vertical={false}
                />
                <XAxis
                  dataKey="month"
                  tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }}
                  axisLine={false}
                  tickLine={false}
                  allowDecimals={false}
                />
                <Tooltip
                  contentStyle={{
                    background: "var(--color-surface-2)",
                    border: "1px solid var(--color-border)",
                    borderRadius: "var(--radius-md)",
                    fontSize: "11px",
                    color: "var(--color-text-primary)",
                  }}
                  cursor={{ stroke: "var(--color-border)", strokeWidth: 1 }}
                />
                <Legend
                  wrapperStyle={{ fontSize: "11px", color: "var(--color-text-tertiary)" }}
                  iconType="circle"
                  iconSize={6}
                />
                <Area
                  type="monotone"
                  dataKey="experiments"
                  stroke="oklch(0.55 0.22 250)"
                  strokeWidth={2}
                  fill="url(#expGrad)"
                  name="Experiments"
                />
                <Area
                  type="monotone"
                  dataKey="evidence"
                  stroke="oklch(0.65 0.18 150)"
                  strokeWidth={2}
                  fill="url(#evGrad)"
                  name="Evidence"
                />
                <Area
                  type="monotone"
                  dataKey="validations"
                  stroke="oklch(0.72 0.18 70)"
                  strokeWidth={2}
                  fill="url(#valGrad)"
                  name="Validations"
                />
              </AreaChart>
            </ResponsiveContainer>
          </ChartContainer>
        </CardContent>
      </div>
    </Card>
  );
}
