"use client";

import { useQuery } from "@tanstack/react-query";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";
import { Card, CardHeader, CardTitle, CardContent, Skeleton } from "@/components/design-system";
import { ChartContainer } from "@/components/a11y/ChartContainer";
import { dashboardService } from "@/lib/mock/services";

export function KnowledgeGrowthChart() {
  const { data, isLoading } = useQuery({
    queryKey: ["knowledge-growth"],
    queryFn: dashboardService.getKnowledgeGrowth,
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
      `${d.month}: ${d.established ?? 0} established, ${d.theory ?? 0} theory, ${d.hypothesis ?? 0} hypothesis`
  );

  return (
    <Card padding="none">
      <div className="p-4">
        <CardHeader className="border-none pb-2">
          <CardTitle>Knowledge Growth</CardTitle>
          <span className="text-xs text-[var(--color-text-tertiary)]">Last 6 months</span>
        </CardHeader>
        <CardContent className="pt-2">
          <ChartContainer
            label="Knowledge Growth stacked bar chart – last 6 months"
            summary={`Stacked bar chart showing knowledge items by status over the last 6 months. ${summaryParts.join(". ")}.`}
            tableData={{
              columns: [
                { key: "month", label: "Month" },
                { key: "established", label: "Established" },
                { key: "theory", label: "Theory" },
                { key: "hypothesis", label: "Hypothesis" },
              ],
              rows: chartData,
            }}
          >
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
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
                />
                <Legend
                  wrapperStyle={{ fontSize: "11px", color: "var(--color-text-tertiary)" }}
                  iconType="circle"
                  iconSize={6}
                />
                <Bar dataKey="established" name="Established" fill="oklch(0.65 0.18 150)" radius={[2, 2, 0, 0]} stackId="a" />
                <Bar dataKey="theory" name="Theory" fill="oklch(0.62 0.18 240)" radius={[0, 0, 0, 0]} stackId="a" />
                <Bar dataKey="hypothesis" name="Hypothesis" fill="oklch(0.55 0.22 250)" radius={[2, 2, 0, 0]} stackId="a" />
              </BarChart>
            </ResponsiveContainer>
          </ChartContainer>
        </CardContent>
      </div>
    </Card>
  );
}
