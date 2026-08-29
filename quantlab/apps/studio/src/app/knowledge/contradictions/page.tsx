"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowLeft, AlertTriangle, Filter } from "lucide-react";
import Link from "next/link";
import { contradictionService } from "@/lib/mock/services.knowledge";
import { Button } from "@/components/design-system/Button";
import { Skeleton } from "@/components/design-system/Skeleton";
import { EmptyState, ErrorState } from "@/components/design-system/EmptyState";
import { ContradictionPanel } from "@/components/knowledge/ContradictionPanel";
import { KnowledgeMetrics } from "@/components/knowledge/KnowledgeMetrics";
import { cn } from "@/lib/utils";

const SEVERITY_OPTIONS = [
  { value: "all", label: "All Severities" },
  { value: "major", label: "Major" },
  { value: "moderate", label: "Moderate" },
  { value: "minor", label: "Minor" },
] as const;

const TYPE_OPTIONS = [
  { value: "all", label: "All Types" },
  { value: "evidence", label: "Evidence" },
  { value: "hypothesis", label: "Hypothesis" },
  { value: "validation", label: "Validation" },
] as const;

const STATUS_OPTIONS = [
  { value: "all", label: "All Statuses" },
  { value: "open", label: "Open" },
  { value: "investigating", label: "Investigating" },
  { value: "resolved", label: "Resolved" },
] as const;

export default function ContradictionExplorerPage() {
  const [severity, setSeverity] = useState("all");
  const [type, setType] = useState("all");
  const [status, setStatus] = useState("all");

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["contradictions", severity, type, status],
    queryFn: () => contradictionService.list({
      severity: severity !== "all" ? severity : undefined,
      type: type !== "all" ? type : undefined,
      status: status !== "all" ? status : undefined,
    }),
  });

  const open = data?.filter((c) => c.status === "open").length ?? 0;
  const investigating = data?.filter((c) => c.status === "investigating").length ?? 0;
  const major = data?.filter((c) => c.severity === "major").length ?? 0;

  return (
    <div className="p-6 space-y-6 max-w-[1000px] mx-auto" aria-label="Contradiction Explorer">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link href="/knowledge">
          <Button variant="ghost" size="sm"><ArrowLeft size={13} /> Library</Button>
        </Link>
        <div className="flex items-center gap-2">
          <AlertTriangle size={16} className="text-[var(--color-warning)]" />
          <h1 className="text-base font-bold text-[var(--color-text-primary)]">Contradiction Explorer</h1>
        </div>
        {data && (
          <div className="text-xs text-[var(--color-text-tertiary)]">
            {data.length} contradiction{data.length !== 1 ? "s" : ""}
          </div>
        )}
      </div>

      {/* Stats row */}
      {data && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid grid-cols-3 gap-4"
          aria-label="Contradiction statistics"
        >
          {[
            { label: "Open", value: open, color: "var(--color-error)", bg: "var(--color-error)/10" },
            { label: "Investigating", value: investigating, color: "var(--color-warning)", bg: "var(--color-warning)/10" },
            { label: "Major Severity", value: major, color: "var(--color-error)", bg: "var(--color-error)/8" },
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

        {[
          { value: severity, setter: setSeverity, options: SEVERITY_OPTIONS, label: "Filter by severity" },
          { value: type, setter: setType, options: TYPE_OPTIONS, label: "Filter by type" },
          { value: status, setter: setStatus, options: STATUS_OPTIONS, label: "Filter by status" },
        ].map((f, i) => (
          <div key={i} className="relative">
            <select
              value={f.value}
              onChange={(e) => f.setter(e.target.value)}
              className={cn(
                "h-8 pl-2.5 pr-7 text-xs rounded-[var(--radius-md)] border border-[var(--color-border)]",
                "bg-[var(--color-surface-2)] text-[var(--color-text-primary)] appearance-none cursor-pointer",
                "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
              )}
              aria-label={f.label}
            >
              {f.options.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </div>
        ))}

        {(severity !== "all" || type !== "all" || status !== "all") && (
          <Button
            variant="ghost"
            size="sm"
            onClick={() => { setSeverity("all"); setType("all"); setStatus("all"); }}
            aria-label="Clear filters"
          >
            Clear
          </Button>
        )}
      </div>

      {/* Content */}
      {error ? (
        <ErrorState onRetry={() => refetch()} />
      ) : isLoading ? (
        <div className="space-y-4">
          {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-40" />)}
        </div>
      ) : !data?.length ? (
        <EmptyState
          icon={<AlertTriangle size={40} />}
          title="No contradictions found"
          description="Adjust filters or all contradictions may be resolved."
        />
      ) : (
        <ContradictionPanel contradictions={data} />
      )}
    </div>
  );
}
