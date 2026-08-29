"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { ArrowUpDown, ArrowUp, ArrowDown, AlertTriangle, TrendingUp } from "lucide-react";
import { cn, formatRelativeTime, formatPercent } from "@/lib/utils";
import { StatusBadge, Badge } from "@/components/design-system/Badge";
import { ResearchProgramBadge } from "./ResearchProgramBadge";
import type { KnowledgeEntity, KnowledgeFilters, ResearchProgram } from "@/types/knowledge";

interface KnowledgeTableProps {
  items: KnowledgeEntity[];
  programs: ResearchProgram[];
  onSelect?: ((id: string) => void) | undefined;
  selectedId?: string | undefined;
  sortBy?: KnowledgeFilters["sortBy"] | undefined;
  sortOrder?: KnowledgeFilters["sortOrder"] | undefined;
  onSort?: ((col: KnowledgeFilters["sortBy"]) => void) | undefined;
}

type Column = {
  key: string;
  label: string;
  sortable?: boolean;
  width?: string;
};

const COLUMNS: Column[] = [
  { key: "id", label: "ID", width: "w-[120px]" },
  { key: "title", label: "Knowledge", sortable: true },
  { key: "status", label: "Status", width: "w-[110px]" },
  { key: "confidence", label: "Confidence", sortable: true, width: "w-[110px]" },
  { key: "program", label: "Program", width: "w-[130px]" },
  { key: "evidence", label: "Evidence", width: "w-[100px]" },
  { key: "citations", label: "Citations", sortable: true, width: "w-[80px]" },
  { key: "updatedAt", label: "Updated", sortable: true, width: "w-[110px]" },
];

export function KnowledgeTable({
  items,
  programs,
  onSelect,
  selectedId,
  sortBy,
  sortOrder,
  onSort,
}: KnowledgeTableProps) {
  const programMap = Object.fromEntries(programs.map((p) => [p.id, p]));

  const SortIcon = ({ col }: { col: string }) => {
    if (sortBy !== col) return <ArrowUpDown size={12} className="opacity-30" />;
    return sortOrder === "asc" ? <ArrowUp size={12} /> : <ArrowDown size={12} />;
  };

  return (
    <div className="overflow-x-auto rounded-[var(--radius-lg)] border border-[var(--color-border)]" role="region" aria-label="Knowledge table">
      <table className="w-full text-xs border-collapse" aria-label="Knowledge entities">
        <thead>
          <tr className="border-b border-[var(--color-border)] bg-[var(--color-surface-2)]">
            {COLUMNS.map((col) => (
              <th
                key={col.key}
                scope="col"
                className={cn(
                  "px-3 py-2.5 text-left text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)]",
                  col.width,
                  col.sortable && "cursor-pointer hover:text-[var(--color-text-primary)] select-none"
                )}
                onClick={col.sortable ? () => onSort?.(col.key as KnowledgeFilters["sortBy"]) : undefined}
                aria-sort={sortBy === col.key ? (sortOrder === "asc" ? "ascending" : "descending") : undefined}
              >
                <span className="flex items-center gap-1">
                  {col.label}
                  {col.sortable && <SortIcon col={col.key} />}
                </span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {items.map((k, i) => {
            const program = programMap[k.researchProgramId];
            const hasContra = k.contradictingEvidence.length > 0 || k.contradictingHypotheses.length > 0;

            return (
              <motion.tr
                key={k.id}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: i * 0.02 }}
                onClick={() => onSelect?.(k.id)}
                onKeyDown={(e) => e.key === "Enter" && onSelect?.(k.id)}
                tabIndex={0}
                role="row"
                aria-selected={selectedId === k.id}
                className={cn(
                  "border-b border-[var(--color-border-subtle)] transition-colors duration-100",
                  "hover:bg-[var(--color-surface-2)] cursor-pointer outline-none",
                  "focus-visible:bg-[var(--color-surface-2)]",
                  selectedId === k.id && "bg-[var(--color-brand-500)]/5"
                )}
              >
                {/* ID */}
                <td className="px-3 py-2.5">
                  <span className="font-mono text-[10px] text-[var(--color-text-tertiary)]">{k.id}</span>
                </td>

                {/* Title */}
                <td className="px-3 py-2.5 max-w-xs">
                  <div className="flex items-start gap-1.5">
                    {hasContra && (
                      <AlertTriangle size={11} className="mt-0.5 shrink-0 text-[var(--color-warning)]" aria-label="Has contradictions" />
                    )}
                    <span className="font-medium text-[var(--color-text-primary)] line-clamp-2 leading-snug">
                      {k.title}
                    </span>
                  </div>
                </td>

                {/* Status */}
                <td className="px-3 py-2.5">
                  <StatusBadge status={k.status} />
                </td>

                {/* Confidence */}
                <td className="px-3 py-2.5">
                  <div className="flex items-center gap-2">
                    <div className="w-16 h-1.5 rounded-full bg-[var(--color-surface-3)] overflow-hidden">
                      <div
                        className="h-full rounded-full transition-all"
                        style={{
                          width: `${k.confidence * 100}%`,
                          backgroundColor:
                            k.confidence >= 0.85
                              ? "var(--color-success)"
                              : k.confidence >= 0.65
                              ? "var(--color-info)"
                              : "var(--color-warning)",
                        }}
                      />
                    </div>
                    <span className="tabular-nums text-[var(--color-text-secondary)]">
                      {formatPercent(k.confidence)}
                    </span>
                  </div>
                </td>

                {/* Program */}
                <td className="px-3 py-2.5">
                  {program ? (
                    <ResearchProgramBadge program={program} size="xs" />
                  ) : (
                    <span className="text-[var(--color-text-disabled)]">—</span>
                  )}
                </td>

                {/* Evidence */}
                <td className="px-3 py-2.5">
                  <div className="flex items-center gap-2">
                    <span className="text-[var(--color-success)] flex items-center gap-0.5">
                      <TrendingUp size={10} />{k.supportingEvidence.length}
                    </span>
                    {hasContra && (
                      <span className="text-[var(--color-error)]">
                        -{k.contradictingEvidence.length + k.contradictingHypotheses.length}
                      </span>
                    )}
                  </div>
                </td>

                {/* Citations */}
                <td className="px-3 py-2.5 tabular-nums text-[var(--color-text-secondary)]">
                  {k.citations}
                </td>

                {/* Updated */}
                <td className="px-3 py-2.5 text-[var(--color-text-tertiary)]">
                  <time dateTime={k.updatedAt}>{formatRelativeTime(k.updatedAt)}</time>
                </td>
              </motion.tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
