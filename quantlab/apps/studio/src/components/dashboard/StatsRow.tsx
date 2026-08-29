"use client";

import { useQuery } from "@tanstack/react-query";
import { FlaskConical, FileText, BookOpen, ShieldCheck } from "lucide-react";
import { MetricCard } from "@/components/design-system";
import { dashboardService } from "@/lib/mock/services";
import { formatPercent } from "@/lib/utils";

export function StatsRow() {
  const { data, isLoading } = useQuery({
    queryKey: ["dashboard-stats"],
    queryFn: dashboardService.getStats,
  });

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
      <MetricCard
        label="Active Experiments"
        value={data?.activeExperiments ?? "—"}
        subValue={`${data?.experimentsThisWeek ?? 0} this week`}
        icon={<FlaskConical size={16} />}
        isLoading={isLoading}
        {...(data ? { trend: 12.5 } : {})}
      />
      <MetricCard
        label="Pending Validations"
        value={data?.pendingValidations ?? "—"}
        subValue="Awaiting review"
        icon={<ShieldCheck size={16} />}
        isLoading={isLoading}
      />
      <MetricCard
        label="Evidence Records"
        value={data?.totalEvidence ?? "—"}
        subValue="Across all experiments"
        icon={<FileText size={16} />}
        isLoading={isLoading}
        trend={8.3}
      />
      <MetricCard
        label="Knowledge Entries"
        value={data?.knowledgeEntries ?? "—"}
        subValue={data ? `${formatPercent(data.successRate)} success rate` : ""}
        icon={<BookOpen size={16} />}
        isLoading={isLoading}
        trend={21.4}
      />
    </div>
  );
}
