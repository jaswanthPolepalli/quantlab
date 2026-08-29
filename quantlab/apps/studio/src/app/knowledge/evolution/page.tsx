"use client";

import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowLeft, TrendingUp } from "lucide-react";
import Link from "next/link";
import {
  AreaChart, Area, BarChart, Bar, LineChart, Line, XAxis, YAxis,
  CartesianGrid, Tooltip, Legend, ResponsiveContainer, RadialBarChart, RadialBar,
} from "recharts";
import { knowledgeChartsService, researchProgramService } from "@/lib/mock/services.knowledge";
import { Button } from "@/components/design-system/Button";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/design-system/Card";
import { Skeleton } from "@/components/design-system/Skeleton";

const CHART_COLORS = {
  established: "#10b981",
  theory: "#6366f1",
  hypothesis: "#f59e0b",
  refuted: "#ef4444",
  supporting: "#10b981",
  contradicting: "#ef4444",
  passed: "#10b981",
  failed: "#ef4444",
  conditional: "#f59e0b",
};

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)] px-3 py-2 text-[11px] shadow-[var(--shadow-panel)]">
      <div className="font-semibold text-[var(--color-text-primary)] mb-1">{label}</div>
      {payload.map((p: any) => (
        <div key={p.name} className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full" style={{ backgroundColor: p.color }} />
          <span className="text-[var(--color-text-secondary)]">{p.name}: </span>
          <span className="font-semibold text-[var(--color-text-primary)]">{p.value}</span>
        </div>
      ))}
    </div>
  );
}

export default function ConfidenceEvolutionPage() {
  const { data: growth } = useQuery({ queryKey: ["knowledge-growth"], queryFn: () => knowledgeChartsService.getKnowledgeGrowth() });
  const { data: trends } = useQuery({ queryKey: ["confidence-trends"], queryFn: () => knowledgeChartsService.getConfidenceTrends() });
  const { data: evidenceData } = useQuery({ queryKey: ["evidence-contribution"], queryFn: () => knowledgeChartsService.getEvidenceContribution() });
  const { data: validations } = useQuery({ queryKey: ["validation-outcomes"], queryFn: () => knowledgeChartsService.getValidationOutcomes() });
  const { data: programConf } = useQuery({ queryKey: ["program-confidence"], queryFn: () => knowledgeChartsService.getProgramConfidence() });

  const isLoading = !growth || !trends || !evidenceData || !validations || !programConf;

  if (isLoading) {
    return (
      <div className="p-6 grid grid-cols-2 gap-6">
        {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-64" />)}
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6 max-w-[1400px] mx-auto" aria-label="Confidence Evolution">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link href="/knowledge">
          <Button variant="ghost" size="sm"><ArrowLeft size={13} /> Library</Button>
        </Link>
        <div className="flex items-center gap-2">
          <TrendingUp size={16} className="text-[var(--color-brand-400)]" />
          <h1 className="text-base font-bold text-[var(--color-text-primary)]">Confidence Evolution</h1>
        </div>
      </div>

      {/* Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Knowledge Growth */}
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.0 }}>
          <Card padding="none" aria-labelledby="knowledge-growth">
            <CardHeader className="px-5 py-4">
              <CardTitle id="knowledge-growth">Knowledge Growth Over Time</CardTitle>
            </CardHeader>
            <CardContent className="px-5 pb-5 pt-2">
              <ResponsiveContainer width="100%" height={220}>
                <AreaChart data={growth} margin={{ top: 4, right: 4, left: -16, bottom: 0 }}>
                  <defs>
                    <linearGradient id="estGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor={CHART_COLORS.established} stopOpacity={0.3} />
                      <stop offset="95%" stopColor={CHART_COLORS.established} stopOpacity={0.02} />
                    </linearGradient>
                    <linearGradient id="theGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor={CHART_COLORS.theory} stopOpacity={0.3} />
                      <stop offset="95%" stopColor={CHART_COLORS.theory} stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" vertical={false} />
                  <XAxis dataKey="month" tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend wrapperStyle={{ fontSize: 10 }} />
                  <Area type="monotone" dataKey="established" name="Established" stroke={CHART_COLORS.established} fill="url(#estGrad)" strokeWidth={2} />
                  <Area type="monotone" dataKey="theory" name="Theory" stroke={CHART_COLORS.theory} fill="url(#theGrad)" strokeWidth={2} />
                  <Area type="monotone" dataKey="hypothesis" name="Hypothesis" stroke={CHART_COLORS.hypothesis} fill="none" strokeWidth={1.5} strokeDasharray="4 2" />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>

        {/* Confidence Trends */}
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}>
          <Card padding="none" aria-labelledby="confidence-trends">
            <CardHeader className="px-5 py-4">
              <CardTitle id="confidence-trends">Top Knowledge Confidence Trends</CardTitle>
            </CardHeader>
            <CardContent className="px-5 pb-5 pt-2">
              <ResponsiveContainer width="100%" height={220}>
                <LineChart margin={{ top: 4, right: 4, left: -16, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" vertical={false} />
                  <XAxis dataKey="dateLabel" type="category" allowDuplicatedCategory={false} tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} tickFormatter={(v) => `${v}%`} />
                  <Tooltip content={<CustomTooltip />} />
                  {trends.slice(0, 5).map((t, i) => (
                    <Line
                      key={t.id}
                      data={t.data.map((d) => ({ ...d, dateLabel: d.date.slice(0, 7), pct: +(d.confidence * 100).toFixed(1) }))}
                      dataKey="pct"
                      name={t.title.slice(0, 22) + "…"}
                      stroke={["#6366f1", "#10b981", "#f59e0b", "#ec4899", "#06b6d4"][i % 5]}
                      strokeWidth={1.5}
                      dot={false}
                      activeDot={{ r: 4 }}
                    />
                  ))}
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>

        {/* Evidence Contribution */}
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
          <Card padding="none" aria-labelledby="evidence-contribution">
            <CardHeader className="px-5 py-4">
              <CardTitle id="evidence-contribution">Evidence Contribution by Program</CardTitle>
            </CardHeader>
            <CardContent className="px-5 pb-5 pt-2">
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={evidenceData} margin={{ top: 4, right: 4, left: -16, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" vertical={false} />
                  <XAxis dataKey="program" tick={{ fontSize: 9, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} interval={0} angle={-30} textAnchor="end" height={40} />
                  <YAxis tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend wrapperStyle={{ fontSize: 10 }} />
                  <Bar dataKey="supporting" name="Supporting" fill={CHART_COLORS.supporting} radius={[3, 3, 0, 0]} />
                  <Bar dataKey="contradicting" name="Contradicting" fill={CHART_COLORS.contradicting} radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>

        {/* Validation Outcomes */}
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}>
          <Card padding="none" aria-labelledby="validation-outcomes">
            <CardHeader className="px-5 py-4">
              <CardTitle id="validation-outcomes">Validation Outcomes Over Time</CardTitle>
            </CardHeader>
            <CardContent className="px-5 pb-5 pt-2">
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={validations} margin={{ top: 4, right: 4, left: -16, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" vertical={false} />
                  <XAxis dataKey="month" tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend wrapperStyle={{ fontSize: 10 }} />
                  <Bar dataKey="passed" name="Passed" stackId="a" fill={CHART_COLORS.passed} radius={[0, 0, 0, 0]} />
                  <Bar dataKey="conditional" name="Conditional" stackId="a" fill={CHART_COLORS.conditional} />
                  <Bar dataKey="failed" name="Failed" stackId="a" fill={CHART_COLORS.failed} radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>

        {/* Program Confidence */}
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="lg:col-span-2">
          <Card padding="none" aria-labelledby="program-confidence">
            <CardHeader className="px-5 py-4">
              <CardTitle id="program-confidence">Average Confidence by Research Program</CardTitle>
            </CardHeader>
            <CardContent className="px-5 pb-5 pt-2">
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={programConf} layout="vertical" margin={{ top: 4, right: 60, left: 100, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border-subtle)" horizontal={false} />
                  <XAxis type="number" domain={[0, 1]} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} />
                  <YAxis type="category" dataKey="program" tick={{ fontSize: 10, fill: "var(--color-text-tertiary)" }} axisLine={false} tickLine={false} width={95} />
                  <Tooltip content={<CustomTooltip />} formatter={(v: number) => `${(v * 100).toFixed(0)}%`} />
                  <Bar dataKey="confidence" name="Avg Confidence" radius={[0, 4, 4, 0]}>
                    {programConf.map((entry, i) => (
                      <rect key={i} fill={entry.color} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </div>
  );
}
