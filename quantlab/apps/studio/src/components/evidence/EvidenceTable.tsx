"use client";

import { ArrowUpDown, ArrowUp, ArrowDown, GitCompare, ExternalLink } from "lucide-react";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { Avatar } from "@/components/design-system/Avatar";
import { Button } from "@/components/design-system/Button";
import { ConfidenceBadge } from "./ConfidenceIndicator";
import { formatDate, cn } from "@/lib/utils";
import type { RichEvidence, EvidenceSort, EvidenceSortField } from "@/types/evidence";

const TYPE_VARIANT: Record<string, string> = {
  quantitative: "brand",
  qualitative: "default",
  statistical: "info",
  computational: "success",
  observational: "warning",
};

interface EvidenceTableProps {
  evidence: RichEvidence[];
  sort: EvidenceSort;
  onSort: (field: EvidenceSortField) => void;
  selectedIds?: Set<string>;
  compareIds?: Set<string>;
  onSelect?: (id: string) => void;
  onCompare?: (id: string) => void;
  onOpen?: (id: string) => void;
  className?: string;
}

interface ColumnDef {
  key: EvidenceSortField | string;
  label: string;
  sortable?: boolean;
  width?: string;
  align?: "left" | "right" | "center";
}

const COLUMNS: ColumnDef[] = [
  { key: "id", label: "ID", width: "100px" },
  { key: "title", label: "Title", sortable: true, width: "auto" },
  { key: "type", label: "Type", sortable: true, width: "110px" },
  { key: "confidence", label: "Confidence", sortable: true, width: "100px", align: "center" },
  { key: "validationStatus", label: "Validation", sortable: true, width: "110px" },
  { key: "researcher", label: "Researcher", width: "130px" },
  { key: "createdAt", label: "Created", sortable: true, width: "100px" },
  { key: "actions", label: "", width: "80px" },
];

export function EvidenceTable({
  evidence,
  sort,
  onSort,
  selectedIds = new Set(),
  compareIds = new Set(),
  onSelect,
  onCompare,
  onOpen,
  className,
}: EvidenceTableProps) {
  function SortIcon({ field }: { field: string }) {
    if (!COLUMNS.find((c) => c.key === field)?.sortable) return null;
    if (sort.field !== field) return <ArrowUpDown size={12} className="text-[var(--color-text-disabled)]" />;
    return sort.direction === "asc" ? (
      <ArrowUp size={12} className="text-[var(--color-brand-400)]" />
    ) : (
      <ArrowDown size={12} className="text-[var(--color-brand-400)]" />
    );
  }

  return (
    <div className={cn("overflow-x-auto", className)}>
      <table
        className="w-full text-sm border-collapse"
        role="table"
        aria-label="Evidence records"
      >
        <thead>
          <tr className="border-b border-[var(--color-border)]">
            {COLUMNS.map((col) => (
              <th
                key={col.key}
                className={cn(
                  "px-3 py-2.5 text-left text-[10px] font-medium uppercase tracking-wider text-[var(--color-text-disabled)] whitespace-nowrap",
                  col.sortable && "cursor-pointer hover:text-[var(--color-text-secondary)] select-none",
                  col.align === "center" && "text-center",
                  col.align === "right" && "text-right"
                )}
                style={{ width: col.width }}
                onClick={() => col.sortable && onSort(col.key as EvidenceSortField)}
                tabIndex={col.sortable ? 0 : -1}
                role={col.sortable ? "columnheader" : undefined}
                aria-sort={
                  col.sortable && sort.field === col.key
                    ? sort.direction === "asc"
                      ? "ascending"
                      : "descending"
                    : undefined
                }
                onKeyDown={(e) => {
                  if (col.sortable && (e.key === "Enter" || e.key === " ")) {
                    e.preventDefault();
                    onSort(col.key as EvidenceSortField);
                  }
                }}
              >
                <span className="inline-flex items-center gap-1.5">
                  {col.label}
                  {col.sortable && <SortIcon field={col.key} />}
                </span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {evidence.map((ev, i) => (
            <tr
              key={ev.id}
              className={cn(
                "border-b border-[var(--color-border-subtle)] transition-colors cursor-pointer",
                i % 2 === 0 ? "bg-transparent" : "bg-[var(--color-surface-0)]/30",
                selectedIds.has(ev.id) && "bg-[var(--color-brand-500)]/5",
                compareIds.has(ev.id) && "bg-[var(--color-info)]/5",
                "hover:bg-[var(--color-surface-2)]"
              )}
              onClick={() => onOpen?.(ev.id)}
              tabIndex={0}
              role="row"
              aria-selected={selectedIds.has(ev.id)}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  onOpen?.(ev.id);
                }
              }}
            >
              <td className="px-3 py-2">
                <span className="font-mono text-[10px] text-[var(--color-text-disabled)]">
                  {ev.id}
                </span>
              </td>
              <td className="px-3 py-2">
                <span className="text-xs font-medium text-[var(--color-text-primary)] line-clamp-1 max-w-xs">
                  {ev.title}
                </span>
                <span className="block text-[10px] text-[var(--color-text-disabled)] mt-0.5">
                  {ev.experimentId} · {ev.researchProgram.split("-").slice(0, 2).join("-")}
                </span>
              </td>
              <td className="px-3 py-2">
                <Badge variant={(TYPE_VARIANT[ev.type] ?? "default") as any} className="text-[10px]">
                  {ev.type}
                </Badge>
              </td>
              <td className="px-3 py-2 text-center">
                <ConfidenceBadge value={ev.confidence} />
              </td>
              <td className="px-3 py-2">
                <StatusBadge status={ev.validationStatus} />
              </td>
              <td className="px-3 py-2">
                <div className="flex items-center gap-1.5">
                  <Avatar name={ev.researcher.name} size="xs" />
                  <span className="text-[11px] text-[var(--color-text-secondary)] truncate max-w-[80px]">
                    {ev.researcher.name.split(" ")[0]}
                  </span>
                </div>
              </td>
              <td className="px-3 py-2 whitespace-nowrap text-[10px] text-[var(--color-text-disabled)]">
                {formatDate(ev.createdAt)}
              </td>
              <td
                className="px-3 py-2"
                onClick={(e) => e.stopPropagation()}
              >
                <div className="flex items-center gap-1">
                  {onCompare && (
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      onClick={() => onCompare(ev.id)}
                      title="Compare"
                      aria-label={`Compare ${ev.id}`}
                      className={compareIds.has(ev.id) ? "text-[var(--color-info)]" : ""}
                    >
                      <GitCompare size={12} />
                    </Button>
                  )}
                  <Button
                    variant="ghost"
                    size="icon-sm"
                    onClick={() => onOpen?.(ev.id)}
                    title="Open"
                    aria-label={`Open ${ev.id}`}
                  >
                    <ExternalLink size={12} />
                  </Button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {evidence.length === 0 && (
        <div className="py-16 text-center text-sm text-[var(--color-text-disabled)]">
          No evidence records match your filters
        </div>
      )}
    </div>
  );
}
