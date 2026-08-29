"use client";

import { Plus, Minus, ArrowRight, GitCompare } from "lucide-react";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { ConfidenceBadge } from "./ConfidenceIndicator";
import { MultiConfidenceChart } from "./ConfidenceChart";
import { cn, formatDate } from "@/lib/utils";
import type { RichEvidence, EvidenceDiff } from "@/types/evidence";

function fmt(v: unknown): string {
  if (v === undefined || v === null) return "—";
  if (typeof v === "number") return v.toFixed(3);
  if (typeof v === "string") return v;
  if (Array.isArray(v)) return v.join(", ");
  return String(v);
}

function buildDiff(a: RichEvidence, b: RichEvidence): EvidenceDiff[] {
  const diffs: EvidenceDiff[] = [];

  function add(field: string, label: string, av: unknown, bv: unknown) {
    const aStr = fmt(av);
    const bStr = fmt(bv);
    const changed = aStr !== bStr;
    diffs.push({
      field,
      label,
      left: av,
      right: bv,
      changed,
      changeType: av === undefined || av === null ? "added" : bv === undefined || bv === null ? "removed" : changed ? "modified" : undefined,
    });
  }

  add("type", "Evidence Type", a.type, b.type);
  add("confidence", "Confidence", `${Math.round(a.confidence * 100)}%`, `${Math.round(b.confidence * 100)}%`);
  add("validationStatus", "Validation Status", a.validationStatus, b.validationStatus);
  add("version", "Version", `v${a.version}`, `v${b.version}`);
  add("experimentId", "Experiment", a.experimentId, b.experimentId);
  add("hypothesisId", "Hypothesis", a.hypothesisId, b.hypothesisId);
  add("datasetId", "Dataset", a.datasetId, b.datasetId);
  add("researchProgram", "Research Program", a.researchProgram, b.researchProgram);
  add("researcher", "Lead Researcher", a.researcher.name, b.researcher.name);
  add("createdAt", "Created", formatDate(a.createdAt), formatDate(b.createdAt));
  add("updatedAt", "Updated", formatDate(a.updatedAt), formatDate(b.updatedAt));

  // Metrics
  const allMetricKeys = [...new Set([...Object.keys(a.metrics), ...Object.keys(b.metrics)])] as (keyof typeof a.metrics)[];
  for (const k of allMetricKeys) {
    const av = a.metrics[k];
    const bv = b.metrics[k];
    const aStr = av !== undefined ? `${(typeof av === "number" && ["returns","maxDrawdown","alpha","winRate"].includes(k) ? (av * 100).toFixed(1) + "%" : av.toFixed(3))}` : "—";
    const bStr = bv !== undefined ? `${(typeof bv === "number" && ["returns","maxDrawdown","alpha","winRate"].includes(k) ? (bv * 100).toFixed(1) + "%" : bv.toFixed(3))}` : "—";
    diffs.push({
      field: `metrics.${k}`,
      label: k.replace(/([A-Z])/g, " $1").trim(),
      left: aStr,
      right: bStr,
      changed: aStr !== bStr,
      changeType: aStr !== bStr ? "modified" : undefined,
    });
  }

  // Validation
  add("validation.status", "Val. Status", a.validation?.status, b.validation?.status);
  add("validation.score", "Val. Score", a.validation?.score, b.validation?.score);

  // Tags
  const aTags = a.tags.sort().join(", ");
  const bTags = b.tags.sort().join(", ");
  add("tags", "Tags", aTags, bTags);

  return diffs;
}

interface EvidenceDiffViewerProps {
  left: RichEvidence;
  right: RichEvidence;
  showAllRows?: boolean;
  className?: string;
}

export function EvidenceDiffViewer({ left, right, showAllRows = false, className }: EvidenceDiffViewerProps) {
  const diffs = buildDiff(left, right);
  const changedCount = diffs.filter((d) => d.changed).length;
  const rows = showAllRows ? diffs : diffs.filter((d) => d.changed || ["type", "confidence", "validationStatus", "version"].includes(d.field));

  return (
    <div className={cn("space-y-6", className)}>
      {/* Header comparison strip */}
      <div className="grid grid-cols-2 gap-4">
        {[left, right].map((ev, i) => (
          <div
            key={ev.id}
            className={cn(
              "rounded-lg border p-4 space-y-2",
              i === 0
                ? "border-[var(--color-brand-500)]/40 bg-[var(--color-brand-500)]/5"
                : "border-[var(--color-success)]/40 bg-[var(--color-success)]/5"
            )}
          >
            <div className="flex items-center gap-2">
              <span className={cn("text-[10px] font-mono font-bold", i === 0 ? "text-[var(--color-brand-300)]" : "text-[var(--color-success)]")}>
                {i === 0 ? "◀ LEFT" : "▶ RIGHT"}
              </span>
              <span className="text-[10px] font-mono text-[var(--color-text-disabled)]">{ev.id}</span>
            </div>
            <div className="text-sm font-semibold text-[var(--color-text-primary)] line-clamp-2">{ev.title}</div>
            <div className="flex items-center gap-2 flex-wrap">
              <Badge variant="outline" className="text-[10px]">{ev.type}</Badge>
              <StatusBadge status={ev.validationStatus} />
              <ConfidenceBadge value={ev.confidence} />
            </div>
          </div>
        ))}
      </div>

      {/* Confidence trend comparison */}
      <div>
        <h3 className="text-xs font-semibold text-[var(--color-text-secondary)] mb-3 uppercase tracking-wider">
          Confidence History
        </h3>
        <MultiConfidenceChart
          datasets={[
            { id: left.id, label: left.id, data: left.confidenceHistory },
            { id: right.id, label: right.id, data: right.confidenceHistory },
          ]}
          height={180}
        />
      </div>

      {/* Diff table */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-xs font-semibold text-[var(--color-text-secondary)] uppercase tracking-wider flex items-center gap-2">
            <GitCompare size={13} />
            Differences ({changedCount} changed)
          </h3>
        </div>
        <div className="rounded-lg border border-[var(--color-border)] overflow-hidden">
          <table className="w-full text-xs" role="table">
            <thead>
              <tr className="bg-[var(--color-surface-2)] border-b border-[var(--color-border)]">
                <th className="px-3 py-2 text-left text-[10px] uppercase tracking-wider text-[var(--color-text-disabled)] w-36">
                  Field
                </th>
                <th className="px-3 py-2 text-left text-[10px] uppercase tracking-wider text-[var(--color-brand-300)]">
                  Left ({left.id})
                </th>
                <th className="px-3 py-2 w-6" />
                <th className="px-3 py-2 text-left text-[10px] uppercase tracking-wider text-[var(--color-success)]">
                  Right ({right.id})
                </th>
              </tr>
            </thead>
            <tbody>
              {rows.map((diff, i) => (
                <tr
                  key={diff.field}
                  className={cn(
                    "border-b border-[var(--color-border-subtle)] transition-colors",
                    i % 2 === 0 ? "bg-transparent" : "bg-[var(--color-surface-0)]/20",
                    diff.changed && "bg-[var(--color-warning)]/5 hover:bg-[var(--color-warning)]/8"
                  )}
                  aria-label={`${diff.label}: ${diff.changed ? "changed" : "unchanged"}`}
                >
                  <td className="px-3 py-2 text-[var(--color-text-disabled)] font-medium">{diff.label}</td>
                  <td className={cn("px-3 py-2", diff.changed && "text-[var(--color-brand-300)] font-medium")}>
                    {diff.changed && diff.changeType === "removed" ? (
                      <span className="flex items-center gap-1"><Minus size={10} className="text-[var(--color-error)]" />{fmt(diff.left)}</span>
                    ) : fmt(diff.left)}
                  </td>
                  <td className="px-2 py-2 text-center">
                    {diff.changed && <ArrowRight size={10} className="text-[var(--color-text-disabled)] mx-auto" />}
                  </td>
                  <td className={cn("px-3 py-2", diff.changed && "text-[var(--color-success)] font-medium")}>
                    {diff.changed && diff.changeType === "added" ? (
                      <span className="flex items-center gap-1"><Plus size={10} className="text-[var(--color-success)]" />{fmt(diff.right)}</span>
                    ) : fmt(diff.right)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
