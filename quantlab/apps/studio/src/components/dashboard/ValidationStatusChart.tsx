"use client";

import { useQuery } from "@tanstack/react-query";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";
import { Card, CardHeader, CardTitle, CardContent, StatusBadge, Skeleton } from "@/components/design-system";
import { dashboardService } from "@/lib/mock/services";

const COLORS = {
  passed: "oklch(0.65 0.18 150)",
  conditionally_passed: "oklch(0.72 0.18 70)",
  in_review: "oklch(0.62 0.18 240)",
  pending: "oklch(0.45 0.006 250)",
  failed: "oklch(0.60 0.22 20)",
};

export function ValidationStatusChart() {
  const { data, isLoading } = useQuery({
    queryKey: ["validation-status"],
    queryFn: dashboardService.getValidationStatus,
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
    ? Object.entries(data)
        .filter(([, v]) => v > 0)
        .map(([key, value]) => ({ name: key, value }))
    : [];

  return (
    <Card padding="none">
      <div className="p-4">
        <CardHeader className="border-none pb-2">
          <CardTitle>Validation Status</CardTitle>
        </CardHeader>
        <CardContent className="pt-2">
          <div className="flex items-center gap-4">
            <ResponsiveContainer width={120} height={120}>
              <PieChart>
                <Pie
                  data={chartData}
                  cx="50%"
                  cy="50%"
                  innerRadius={35}
                  outerRadius={55}
                  strokeWidth={0}
                  dataKey="value"
                >
                  {chartData.map((entry) => (
                    <Cell
                      key={entry.name}
                      fill={COLORS[entry.name as keyof typeof COLORS] ?? "var(--color-border)"}
                    />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    background: "var(--color-surface-2)",
                    border: "1px solid var(--color-border)",
                    borderRadius: "var(--radius-md)",
                    fontSize: "11px",
                    color: "var(--color-text-primary)",
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="space-y-1.5 flex-1">
              {chartData.map((entry) => (
                <div key={entry.name} className="flex items-center justify-between">
                  <StatusBadge status={entry.name} variant="dot" />
                  <span className="text-xs font-medium tabular-nums text-[var(--color-text-primary)]">
                    {entry.value}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </div>
    </Card>
  );
}
