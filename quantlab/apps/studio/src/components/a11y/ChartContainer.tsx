"use client";

import { useState, useId } from "react";
import { cn } from "@/lib/utils";

/**
 * ChartContainer – wraps any Recharts / SVG chart with:
 *  - role="img" + aria-label on the outer div
 *  - A visually-hidden accessible summary paragraph
 *  - An optional collapsible data table for screen reader / keyboard users
 *
 * WCAG 2.2 SC 1.1.1 Non-text Content, 1.4.5 Images of Text, 4.1.2 Name, Role, Value
 */

interface Column {
  key: string;
  label: string;
}

interface Row {
  [key: string]: string | number;
}

interface ChartContainerProps {
  /** Short, descriptive label read by screen readers (replaces the visual title) */
  label: string;
  /** One or two sentence plain-text description of what the chart shows */
  summary: string;
  /** Optional table fallback data */
  tableData?: {
    columns: Column[];
    rows: Row[];
  };
  className?: string;
  children: React.ReactNode;
}

export function ChartContainer({
  label,
  summary,
  tableData,
  className,
  children,
}: ChartContainerProps) {
  const [showTable, setShowTable] = useState(false);
  const summaryId = useId();
  const tableId = useId();

  return (
    <div className={cn("relative", className)}>
      {/* Chart region – role="img" with full accessible description */}
      <div
        role="img"
        aria-label={label}
        aria-describedby={summaryId}
      >
        {children}
      </div>

      {/* Visually-hidden accessible summary */}
      <p id={summaryId} className="sr-only">
        {summary}
      </p>

      {/* Table toggle – visible to all, essential for keyboard / SR users */}
      {tableData && (
        <div className="mt-2">
          <button
            onClick={() => setShowTable((v) => !v)}
            aria-expanded={showTable}
            aria-controls={tableId}
            className={cn(
              "text-[10px] font-medium underline underline-offset-2 transition-colors",
              "text-[var(--color-text-disabled)] hover:text-[var(--color-text-secondary)]",
              "focus-visible:outline focus-visible:outline-2 focus-visible:outline-[var(--color-brand-400)]",
              "focus-visible:rounded-[var(--radius-sm)]"
            )}
          >
            {showTable ? "Hide data table" : "View as data table"}
          </button>

          {showTable && (
            <div id={tableId} className="mt-2 overflow-x-auto">
              <table
                className="w-full text-xs border-collapse"
                aria-label={`${label} – data table`}
              >
                <thead>
                  <tr>
                    {tableData.columns.map((col) => (
                      <th
                        key={col.key}
                        scope="col"
                        className="px-2 py-1.5 text-left font-semibold text-[var(--color-text-secondary)] border-b border-[var(--color-border)] bg-[var(--color-surface-2)]"
                      >
                        {col.label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {tableData.rows.map((row, i) => (
                    <tr
                      key={i}
                      className={cn(
                        "border-b border-[var(--color-border-subtle)]",
                        i % 2 === 0 ? "bg-transparent" : "bg-[var(--color-surface-1)]"
                      )}
                    >
                      {tableData.columns.map((col) => (
                        <td
                          key={col.key}
                          className="px-2 py-1.5 text-[var(--color-text-secondary)] tabular-nums"
                        >
                          {row[col.key] ?? "—"}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
