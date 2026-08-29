"use client";

import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowLeft, Lightbulb, BarChart2, Filter } from "lucide-react";
import Link from "next/link";
import { useState, useMemo } from "react";
import { knowledgeExplorerService, researchProgramService } from "@/lib/mock/services.knowledge";
import { Button } from "@/components/design-system/Button";
import { Skeleton } from "@/components/design-system/Skeleton";
import { EmptyState, ErrorState } from "@/components/design-system/EmptyState";
import { RecommendationPanel } from "@/components/knowledge/RecommendationPanel";
import { ResearchProgramBadge } from "@/components/knowledge/ResearchProgramBadge";
import { StatusBadge } from "@/components/design-system/Badge";
import { cn } from "@/lib/utils";
import type { KnowledgeRecommendation } from "@/types/knowledge";

interface EnrichedRec extends KnowledgeRecommendation {
  knowledgeId: string;
  knowledgeTitle: string;
  programId: string;
}

const PRIORITY_OPTIONS = [
  { value: "all", label: "All Priorities" },
  { value: "high", label: "High" },
  { value: "medium", label: "Medium" },
  { value: "low", label: "Low" },
] as const;

export default function RecommendationCenterPage() {
  const [priority, setPriority] = useState("all");
  const [programId, setProgramId] = useState("all");

  const { data: knowledgeData, isLoading, error } = useQuery({
    queryKey: ["knowledge-all-recs"],
    queryFn: () => knowledgeExplorerService.list({}, 1, 80),
  });

  const { data: programs = [] } = useQuery({
    queryKey: ["research-programs"],
    queryFn: () => researchProgramService.list(),
    staleTime: 60_000,
  });

  const programMap = Object.fromEntries(programs.map((p) => [p.id, p]));

  const allRecs: EnrichedRec[] = useMemo(() => {
    if (!knowledgeData) return [];
    const result: EnrichedRec[] = [];
    for (const k of knowledgeData.data) {
      for (const r of k.recommendations) {
        result.push({
          ...r,
          knowledgeId: k.id,
          knowledgeTitle: k.title,
          programId: k.researchProgramId,
        });
      }
    }
    return result;
  }, [knowledgeData]);

  const filtered = useMemo(() => {
    let result = allRecs;
    if (priority !== "all") result = result.filter((r) => r.priority === priority);
    if (programId !== "all") result = result.filter((r) => r.programId === programId);
    return result;
  }, [allRecs, priority, programId]);

  // Group by knowledge entity
  const grouped = useMemo(() => {
    const map = new Map<string, EnrichedRec[]>();
    for (const r of filtered) {
      const key = r.knowledgeId;
      if (!map.has(key)) map.set(key, []);
      map.get(key)!.push(r);
    }
    return Array.from(map.entries()).map(([kId, recs]) => ({
      kId,
      kTitle: recs[0]!.knowledgeTitle,
      programId: recs[0]!.programId,
      recs,
      highCount: recs.filter((r) => r.priority === "high").length,
    })).sort((a, b) => b.highCount - a.highCount);
  }, [filtered]);

  const totalHigh = allRecs.filter((r) => r.priority === "high").length;
  const totalMed = allRecs.filter((r) => r.priority === "medium").length;

  return (
    <div className="p-6 space-y-6 max-w-[1100px] mx-auto" aria-label="Recommendation Center">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link href="/knowledge">
          <Button variant="ghost" size="sm"><ArrowLeft size={13} /> Library</Button>
        </Link>
        <div className="flex items-center gap-2">
          <Lightbulb size={16} className="text-[var(--color-warning)]" />
          <h1 className="text-base font-bold text-[var(--color-text-primary)]">Recommendation Center</h1>
        </div>
      </div>

      {/* Stats */}
      {!isLoading && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid grid-cols-3 gap-4"
          aria-label="Recommendation statistics"
        >
          {[
            { label: "Total Recommendations", value: allRecs.length, color: "var(--color-brand-400)" },
            { label: "High Priority", value: totalHigh, color: "var(--color-error)" },
            { label: "Medium Priority", value: totalMed, color: "var(--color-warning)" },
          ].map((s) => (
            <div
              key={s.label}
              className="rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-1)] p-4"
              aria-label={`${s.label}: ${s.value}`}
            >
              <div className="text-2xl font-bold tabular-nums" style={{ color: s.color }}>{s.value}</div>
              <div className="text-[11px] text-[var(--color-text-tertiary)] mt-1">{s.label}</div>
            </div>
          ))}
        </motion.div>
      )}

      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <Filter size={13} className="text-[var(--color-text-tertiary)]" />
        <div className="relative">
          <select
            value={priority}
            onChange={(e) => setPriority(e.target.value)}
            className={cn(
              "h-8 pl-2.5 pr-7 text-xs rounded-[var(--radius-md)] border border-[var(--color-border)]",
              "bg-[var(--color-surface-2)] text-[var(--color-text-primary)] appearance-none cursor-pointer",
              "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
            )}
            aria-label="Filter by priority"
          >
            {PRIORITY_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </div>
        <div className="relative">
          <select
            value={programId}
            onChange={(e) => setProgramId(e.target.value)}
            className={cn(
              "h-8 pl-2.5 pr-7 text-xs rounded-[var(--radius-md)] border border-[var(--color-border)]",
              "bg-[var(--color-surface-2)] text-[var(--color-text-primary)] appearance-none cursor-pointer",
              "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
            )}
            aria-label="Filter by research program"
          >
            <option value="all">All Programs</option>
            {programs.map((p) => (
              <option key={p.id} value={p.id}>{p.id}: {p.name.slice(0, 20)}</option>
            ))}
          </select>
        </div>
        {(priority !== "all" || programId !== "all") && (
          <Button variant="ghost" size="sm" onClick={() => { setPriority("all"); setProgramId("all"); }}>Clear</Button>
        )}
        <span className="ml-auto text-xs text-[var(--color-text-tertiary)]" aria-live="polite">
          {filtered.length} recommendation{filtered.length !== 1 ? "s" : ""}
        </span>
      </div>

      {/* Content */}
      {isLoading ? (
        <div className="space-y-4">
          {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-40" />)}
        </div>
      ) : error ? (
        <ErrorState />
      ) : grouped.length === 0 ? (
        <EmptyState
          icon={<Lightbulb size={40} />}
          title="No recommendations"
          description="All research areas are on track or no recommendations have been generated."
        />
      ) : (
        <div className="space-y-6">
          {grouped.map(({ kId, kTitle, programId: pid, recs: kRecs }, i) => {
            const prog = programMap[pid];
            return (
              <motion.section
                key={kId}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.04 }}
                className="rounded-[var(--radius-xl)] border border-[var(--color-border)] bg-[var(--color-surface-1)] overflow-hidden"
                aria-labelledby={`rec-group-${kId}`}
              >
                <div className="px-5 py-4 border-b border-[var(--color-border-subtle)] flex items-start gap-3">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1 flex-wrap">
                      <span className="font-mono text-[10px] text-[var(--color-text-tertiary)]">{kId}</span>
                      {prog && <ResearchProgramBadge program={prog} size="xs" />}
                      {kRecs.some((r) => r.priority === "high") && (
                        <span className="text-[10px] text-[var(--color-error)] font-medium">
                          {kRecs.filter((r) => r.priority === "high").length} high priority
                        </span>
                      )}
                    </div>
                    <h2 id={`rec-group-${kId}`} className="text-[13px] font-semibold text-[var(--color-text-primary)] leading-snug">
                      {kTitle}
                    </h2>
                  </div>
                  <Link href={`/knowledge/${kId}`}>
                    <Button variant="ghost" size="xs" aria-label={`View knowledge detail for ${kTitle}`}>
                      View
                    </Button>
                  </Link>
                </div>
                <div className="p-5">
                  <RecommendationPanel recommendations={kRecs} />
                </div>
              </motion.section>
            );
          })}
        </div>
      )}
    </div>
  );
}
