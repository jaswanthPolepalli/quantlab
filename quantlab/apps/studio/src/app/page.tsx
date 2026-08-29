import type { Metadata } from "next";
import { StatsRow } from "@/components/dashboard/StatsRow";
import { ResearchProgressChart } from "@/components/dashboard/ResearchProgressChart";
import { ValidationStatusChart } from "@/components/dashboard/ValidationStatusChart";
import { EvidenceSummaryChart } from "@/components/dashboard/EvidenceSummaryChart";
import { KnowledgeGrowthChart } from "@/components/dashboard/KnowledgeGrowthChart";
import { RecentExperiments } from "@/components/dashboard/RecentExperiments";
import { RecentActivity } from "@/components/dashboard/RecentActivity";

export const metadata: Metadata = {
  title: "Dashboard",
};

export default function DashboardPage() {
  return (
    <div className="p-6 space-y-6 max-w-[1600px] mx-auto">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-[var(--color-text-primary)] tracking-tight">
          Good morning, Arjun.
        </h2>
        <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
          Here's what's happening in your research workspace today.
        </p>
      </div>

      {/* Stats row */}
      <StatsRow />

      {/* Main grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Left column – 2/3 */}
        <div className="lg:col-span-2 space-y-4">
          <ResearchProgressChart />
          <RecentExperiments />
        </div>

        {/* Right column – 1/3 */}
        <div className="space-y-4">
          <ValidationStatusChart />
          <EvidenceSummaryChart />
          <KnowledgeGrowthChart />
        </div>
      </div>

      {/* Activity feed */}
      <div className="grid grid-cols-1 gap-4">
        <RecentActivity />
      </div>
    </div>
  );
}
