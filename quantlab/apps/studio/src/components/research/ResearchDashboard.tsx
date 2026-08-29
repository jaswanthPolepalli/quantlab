"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  FlaskConical, Plus, ArrowRight, Lightbulb, BookOpen,
  TrendingUp, Clock, CheckCircle2, BarChart2, Play, FileText,
  ChevronRight, Activity,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Card, Badge } from "@/components/design-system";
import { StatusBadge } from "@/components/design-system/Badge";
import { ResearchJourney } from "./ResearchJourney";
import { useResearchStore } from "@/lib/store/research";
import { MOCK_HYPOTHESES, MOCK_RESEARCH_REPORTS } from "@/lib/mock/research";
import { experimentService, evidenceService, validationService } from "@/lib/mock/services";
import { formatRelativeTime, formatDate } from "@/lib/utils";
import type { Hypothesis } from "@/types/research";

// ── Quick stats ───────────────────────────────────────────────────────────────

function QuickStats() {
  const { data: expsResp } = useQuery({ queryKey: ["experiments"], queryFn: () => experimentService.list() });
  const { data: evidResp } = useQuery({ queryKey: ["evidence-list"], queryFn: () => evidenceService.list() });
  const { data: valResp } = useQuery({ queryKey: ["validations"], queryFn: () => validationService.list() });

  const exps = expsResp?.data ?? [];
  const evids = evidResp?.data ?? [];
  const vals = valResp?.data ?? [];

  const stats = [
    { label: "Active Hypotheses", value: MOCK_HYPOTHESES.filter((h) => h.status === "testing" || h.status === "active").length, icon: Lightbulb, color: "text-[var(--color-brand-400)]", bg: "bg-[var(--color-brand-500)]/10" },
    { label: "Running Experiments", value: exps.filter((e) => e.status === "running").length, icon: FlaskConical, color: "text-[var(--color-info)]", bg: "bg-[var(--color-info)]/10" },
    { label: "Evidence Items", value: evids.length, icon: FileText, color: "text-[var(--color-success)]", bg: "bg-[var(--color-success)]/10" },
    { label: "Pending Validations", value: vals.filter((v) => v.status === "in_review" || v.status === "pending").length, icon: CheckCircle2, color: "text-[var(--color-warning)]", bg: "bg-[var(--color-warning)]/10" },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
      {stats.map((stat, idx) => {
        const Icon = stat.icon;
        return (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.06 }}
          >
            <Card padding="md" className="flex items-center gap-3">
              <div className={cn("h-10 w-10 rounded-[var(--radius-md)] flex items-center justify-center shrink-0", stat.bg)}>
                <Icon size={18} className={stat.color} />
              </div>
              <div>
                <p className="text-xl font-bold tabular-nums text-[var(--color-text-primary)]">{stat.value}</p>
                <p className="text-[10px] text-[var(--color-text-tertiary)]">{stat.label}</p>
              </div>
            </Card>
          </motion.div>
        );
      })}
    </div>
  );
}

// ── Hypothesis card ───────────────────────────────────────────────────────────

const HYP_STATUS_BADGE: Record<string, "outline" | "brand" | "info" | "success" | "error" | "warning" | "default"> = {
  draft: "outline",
  active: "brand",
  testing: "info",
  validated: "success",
  rejected: "error",
  archived: "default",
};

function HypothesisCard({ hyp, onStart }: { hyp: Hypothesis; onStart: (id: string) => void }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -1 }}
    >
      <Card padding="md" className="space-y-3">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-2.5 min-w-0">
            <Lightbulb size={16} className="text-[var(--color-brand-400)] shrink-0 mt-0.5" />
            <div className="min-w-0">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-[10px] font-mono text-[var(--color-text-disabled)]">{hyp.id}</span>
                <Badge variant={HYP_STATUS_BADGE[hyp.status] ?? "default"} className="text-[9px]">
                  {hyp.status}
                </Badge>
              </div>
              <p className="text-sm font-semibold text-[var(--color-text-primary)] mt-0.5 leading-snug">
                {hyp.title}
              </p>
            </div>
          </div>
          <Button
            variant="ghost"
            size="xs"
            onClick={() => onStart(hyp.id)}
            className="shrink-0"
          >
            <Play size={11} />
            {hyp.status === "draft" ? "Start" : "Continue"}
          </Button>
        </div>
        <p className="text-xs text-[var(--color-text-tertiary)] line-clamp-2 leading-relaxed">
          {hyp.statement}
        </p>
        <div className="flex items-center gap-2 flex-wrap">
          {hyp.tags.slice(0, 4).map((tag) => (
            <span key={tag} className="text-[10px] px-1.5 py-0.5 rounded bg-[var(--color-surface-3)] text-[var(--color-text-tertiary)]">
              {tag}
            </span>
          ))}
        </div>
        <div className="flex items-center justify-between text-[10px] text-[var(--color-text-disabled)] pt-1 border-t border-[var(--color-border-subtle)]">
          <span>{formatDate(hyp.createdAt)}</span>
          <span>{hyp.objectives.length} objectives • {hyp.successCriteria.length} criteria</span>
        </div>
      </Card>
    </motion.div>
  );
}

// ── Journey steps guide ───────────────────────────────────────────────────────

const JOURNEY_STEPS_GUIDE = [
  { icon: "💡", label: "Hypothesis", desc: "Define and formalise your research question" },
  { icon: "⚗️", label: "Experiment", desc: "Configure datasets, features, and parameters" },
  { icon: "🔍", label: "Qualification", desc: "Review dataset quality and approve" },
  { icon: "▶", label: "Execution", desc: "Monitor live backtest with streaming logs" },
  { icon: "📋", label: "Evidence", desc: "Review results, checksums, and relationships" },
  { icon: "✔", label: "Validation", desc: "Peer review statistical and methodological findings" },
  { icon: "📄", label: "Report", desc: "Generate, preview, and publish the research report" },
];

// ── Main dashboard ────────────────────────────────────────────────────────────

export function ResearchDashboard() {
  const [journeyOpen, setJourneyOpen] = useState(false);
  const { startNewJourney, loadJourney, setJourneyActive, isJourneyActive } = useResearchStore();

  const handleNewJourney = () => {
    startNewJourney();
    setJourneyOpen(true);
  };

  const handleLoadHypothesis = (id: string) => {
    loadJourney(id);
    setJourneyOpen(true);
  };

  // If journey is active and open, render full-page journey
  if (journeyOpen) {
    return (
      <div className="h-full">
        <ResearchJourney onClose={() => setJourneyOpen(false)} />
      </div>
    );
  }

  return (
    <div className="p-6 space-y-8 max-w-[1200px] mx-auto">
      {/* Header */}
      <div className="flex items-start justify-between gap-4 flex-wrap">
        <div>
          <h2 className="text-2xl font-bold text-[var(--color-text-primary)] tracking-tight flex items-center gap-2">
            <Activity size={22} className="text-[var(--color-brand-400)]" />
            Research Workspace
          </h2>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
            Your end-to-end quantitative research environment. Create hypotheses, run experiments, and publish findings.
          </p>
        </div>
        <Button variant="primary" size="md" onClick={handleNewJourney}>
          <Plus size={15} />
          New Research Journey
        </Button>
      </div>

      {/* Quick stats */}
      <QuickStats />

      {/* Journey flow guide */}
      <Card padding="lg" className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Research Journey</h3>
          <Button variant="ghost" size="sm" onClick={handleNewJourney}>
            Start New <ArrowRight size={13} />
          </Button>
        </div>
        <div className="flex items-start gap-0 overflow-x-auto pb-2">
          {JOURNEY_STEPS_GUIDE.map((step, idx) => (
            <div key={step.label} className="flex items-center shrink-0">
              <div className="flex flex-col items-center gap-1.5 w-24">
                <div className="h-10 w-10 rounded-full bg-[var(--color-surface-3)] border border-[var(--color-border)] flex items-center justify-center text-lg">
                  {step.icon}
                </div>
                <p className="text-[11px] font-semibold text-[var(--color-text-primary)] text-center leading-tight">{step.label}</p>
                <p className="text-[9px] text-[var(--color-text-disabled)] text-center leading-tight">{step.desc}</p>
              </div>
              {idx < JOURNEY_STEPS_GUIDE.length - 1 && (
                <ChevronRight size={16} className="text-[var(--color-border)] mx-1 mt-[-20px] shrink-0" />
              )}
            </div>
          ))}
        </div>
      </Card>

      {/* Active Hypotheses */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">
            Hypotheses
            <Badge variant="default" className="ml-2 text-[10px]">{MOCK_HYPOTHESES.length}</Badge>
          </h3>
          <Button variant="ghost" size="sm" onClick={handleNewJourney}>
            <Plus size={12} /> New Hypothesis
          </Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {MOCK_HYPOTHESES.map((hyp) => (
            <HypothesisCard key={hyp.id} hyp={hyp} onStart={handleLoadHypothesis} />
          ))}
        </div>
      </div>

      {/* Recent Reports */}
      {MOCK_RESEARCH_REPORTS.length > 0 && (
        <div className="space-y-4">
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">
            Published Reports
            <Badge variant="success" className="ml-2 text-[10px]">{MOCK_RESEARCH_REPORTS.filter((r) => r.status === "published").length}</Badge>
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {MOCK_RESEARCH_REPORTS.map((rpt, idx) => (
              <motion.div
                key={rpt.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: idx * 0.08 }}
              >
                <Card padding="md" hover className="space-y-2" onClick={() => {
                  loadJourney(rpt.hypothesis);
                  setJourneyOpen(true);
                }}>
                  <div className="flex items-start gap-3">
                    <div className="h-9 w-9 shrink-0 rounded-[var(--radius-md)] bg-[var(--color-success)]/10 flex items-center justify-center">
                      <FileText size={16} className="text-[var(--color-success)]" />
                    </div>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-[10px] font-mono text-[var(--color-text-disabled)]">{rpt.id}</span>
                        <Badge variant={rpt.status === "published" ? "success" : "outline"} className="text-[9px]">{rpt.status}</Badge>
                      </div>
                      <p className="text-sm font-semibold text-[var(--color-text-primary)] mt-0.5 leading-snug">{rpt.title}</p>
                    </div>
                  </div>
                  <p className="text-xs text-[var(--color-text-tertiary)] line-clamp-2 leading-relaxed">{rpt.executiveSummary}</p>
                  <div className="flex items-center gap-2 text-[10px] text-[var(--color-text-disabled)]">
                    <Clock size={10} />
                    {rpt.publishedAt ? formatDate(rpt.publishedAt) : formatDate(rpt.createdAt)}
                    <span className="ml-auto">{rpt.evidenceIds.length} evidence · {rpt.validationIds.length} validation</span>
                  </div>
                </Card>
              </motion.div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
