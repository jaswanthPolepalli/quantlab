"use client";

import { useQuery } from "@tanstack/react-query";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { Card, CardHeader, CardTitle, CardContent, Skeleton } from "@/components/design-system";
import { ChartContainer } from "@/components/a11y/ChartContainer";
import { dashboardService } from "@/lib/mock/services";
import { slugToTitle } from "@/lib/utils";

const COLORS = [
  "oklch(0.55 0.22 250)",
  "oklch(0.65 0.18 150)",
  "oklch(0.62 0.18 240)",
  "oklch(0.72 0.18 70)",
  "oklch(0.60 0.22 20)",
];

export function EvidenceSummaryChart() {
  const { data, isLoading } = useQuery({
    queryKey: ["evidence-summary"],
    queryFn: dashboardService.getEvidenceSummary,
  });

  if (isLoading) {
    return (
      <Card padding="none">
        <div className="p-4">
          <Skeleton className="h-4 w-36 mb-4" />
          <Skeleton className="h-40 w-full" />
        </div>
      </Card>
    );
  }

  const chartData = data
    ? Object.entries(data).map(([key, value]) => ({
        name: slugToTitle(key),
        value,
      }))
    : [];

  return (
    <Card padding="none">
      <div className="p-4">
        <CardHeader className="border-none pb-2">
          <CardTitle>Evidence by Type</CardTitle>
        </CardHeader>
        <CardContent className="pt-2">
          <ChartContainer
            label="Evidence by Type bar chart"
            summary={`Bar chart showing evidence counts by type. ${chartData.map((d) => `${d.name}: ${d.value}`).join(", ")}.`}
            tableData={{
              columns: [
                { key: "name", label: "Evidence Type" },
                { key: "value", label: "Count" },
              ],
              rows: chartData,
            }}
          >
            <ResponsiveContainer width="100%" height={140}>
              <BarChart
                data={chartData}
                margin={{ top: 4, right: 4, left: -24, bottom: 0 }}
              >
                <XAxis
                  dataKey="name"
                  tick={{ fontSize: 9, fill: "var(--color-text-tertiary)" }}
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
                  cursor={{ fill: "var(--color-surface-2)" }}
                />
                <Bar dataKey="value" radius={[3, 3, 0, 0]}>
                  {chartData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </ChartContainer>
        </CardContent>
      </div>
    </Card>
  );
}
