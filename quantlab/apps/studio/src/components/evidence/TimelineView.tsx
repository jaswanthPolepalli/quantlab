"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Filter, ChevronDown, ChevronRight, Clock, Shield, Link2, Edit, AlertTriangle } from "lucide-react";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { Avatar } from "@/components/design-system/Avatar";
import { Button } from "@/components/design-system/Button";
import { ConfidenceBadge } from "./ConfidenceIndicator";
import { formatDateTime, formatDate, cn } from "@/lib/utils";
import type { TimelineEvent } from "@/types/evidence";

const EVENT_CONFIG: Record<TimelineEvent["type"], { icon: React.ReactNode; label: string; color: string }> = {
  created: { icon: <Shield size={11} />, label: "Created", color: "var(--color-success)" },
  updated: { icon: <Edit size={11} />, label: "Updated", color: "var(--color-brand-400)" },
  validated: { icon: <Shield size={11} />, label: "Validated", color: "var(--color-info)" },
  related: { icon: <Link2 size={11} />, label: "Linked", color: "var(--color-warning)" },
  retracted: { icon: <AlertTriangle size={11} />, label: "Retracted", color: "var(--color-error)" },
};

interface TimelineViewProps {
  events: TimelineEvent[];
  onSelectEvidence?: (id: string) => void;
  className?: string;
}

export function TimelineView({ events, onSelectEvidence, className }: TimelineViewProps) {
  const [groupBy, setGroupBy] = useState<"date" | "program" | "experiment">("date");
  const [expandedGroups, setExpandedGroups] = useState<Set<string>>(new Set(["all"]));
  const [filterType, setFilterType] = useState<TimelineEvent["type"] | "all">("all");

  const filtered = events.filter((e) => filterType === "all" || e.type === filterType);

  // Group events
  const groups = (() => {
    const map = new Map<string, TimelineEvent[]>();
    for (const ev of filtered) {
      let key: string;
      if (groupBy === "date") key = formatDate(ev.timestamp);
      else if (groupBy === "program") key = ev.researchProgram;
      else key = ev.experimentId;
      if (!map.has(key)) map.set(key, []);
      map.get(key)!.push(ev);
    }
    return [...map.entries()].sort(([a], [b]) => b.localeCompare(a));
  })();

  function toggleGroup(key: string) {
    setExpandedGroups((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
  }

  return (
    <div className={cn("space-y-4", className)}>
      {/* Controls */}
      <div className="flex items-center gap-2 flex-wrap">
        {/* Group by */}
        <div className="flex items-center gap-1 bg-[var(--color-surface-2)] rounded-lg p-0.5 border border-[var(--color-border)]">
          {(["date", "program", "experiment"] as const).map((g) => (
            <button
              key={g}
              onClick={() => setGroupBy(g)}
              className={cn(
                "px-3 py-1.5 text-xs rounded-md transition-all capitalize",
                groupBy === g
                  ? "bg-[var(--color-surface-3)] text-[var(--color-text-primary)] font-medium"
                  : "text-[var(--color-text-tertiary)] hover:text-[var(--color-text-secondary)]"
              )}
              aria-pressed={groupBy === g}
            >
              {g}
            </button>
          ))}
        </div>

        {/* Event type filter */}
        <div className="flex items-center gap-1 ml-2">
          <Filter size={12} className="text-[var(--color-text-disabled)]" />
          {(["all", "created", "updated", "validated", "related"] as const).map((t) => (
            <button
              key={t}
              onClick={() => setFilterType(t)}
              aria-pressed={filterType === t}
              className={cn(
                "px-2 py-1 rounded text-[10px] border transition-all capitalize",
                filterType === t
                  ? "bg-[var(--color-brand-500)]/20 border-[var(--color-brand-500)]/40 text-[var(--color-brand-300)]"
                  : "border-[var(--color-border)] text-[var(--color-text-disabled)] hover:text-[var(--color-text-secondary)]"
              )}
            >
              {t}
            </button>
          ))}
        </div>

        <span className="ml-auto text-xs text-[var(--color-text-disabled)]">
          {filtered.length} events
        </span>
      </div>

      {/* Timeline groups */}
      <div className="space-y-2" role="feed" aria-label="Evidence timeline">
        {groups.map(([groupKey, groupEvents]) => {
          const isExpanded = expandedGroups.has(groupKey);
          return (
            <div key={groupKey} className="rounded-lg border border-[var(--color-border)] overflow-hidden">
              {/* Group header */}
              <button
                onClick={() => toggleGroup(groupKey)}
                aria-expanded={isExpanded}
                className="w-full flex items-center gap-3 px-4 py-3 bg-[var(--color-surface-1)] hover:bg-[var(--color-surface-2)] transition-colors text-left"
              >
                {isExpanded ? (
                  <ChevronDown size={14} className="text-[var(--color-text-disabled)] shrink-0" />
                ) : (
                  <ChevronRight size={14} className="text-[var(--color-text-disabled)] shrink-0" />
                )}
                <span className="text-sm font-semibold text-[var(--color-text-primary)]">{groupKey}</span>
                <Badge variant="outline" className="text-[10px] ml-auto">
                  {groupEvents.length} event{groupEvents.length !== 1 ? "s" : ""}
                </Badge>
              </button>

              {/* Group events */}
              <AnimatePresence>
                {isExpanded && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                  >
                    <div className="px-4 py-3 space-y-0 bg-[var(--color-surface-0)]/50">
                      {groupEvents.map((ev, i) => (
                        <TimelineEventRow
                          key={ev.id}
                          event={ev}
                          isLast={i === groupEvents.length - 1}
                          onSelect={() => onSelectEvidence?.(ev.evidenceId)}
                        />
                      ))}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          );
        })}

        {groups.length === 0 && (
          <div className="py-16 text-center text-xs text-[var(--color-text-disabled)]">
            No timeline events match the current filters
          </div>
        )}
      </div>
    </div>
  );
}

// ── Single event row ──────────────────────────────────────────────────────────

function TimelineEventRow({
  event: ev,
  isLast,
  onSelect,
}: {
  event: TimelineEvent;
  isLast: boolean;
  onSelect: () => void;
}) {
  const config = EVENT_CONFIG[ev.type];

  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      className="relative flex gap-3 pb-4 cursor-pointer group"
      onClick={onSelect}
      role="article"
      aria-label={`Timeline event: ${ev.description}`}
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onSelect();
        }
      }}
    >
      {/* Spine */}
      {!isLast && (
        <div className="absolute left-[14px] top-7 bottom-0 w-px bg-[var(--color-border-subtle)]" />
      )}

      {/* Icon */}
      <div
        className="relative z-10 flex h-7 w-7 shrink-0 items-center justify-center rounded-full border-2 transition-all"
        style={{
          borderColor: config.color + "60",
          backgroundColor: config.color + "20",
          color: config.color,
        }}
      >
        {config.icon}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0 pt-0.5">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <div className="flex items-center gap-2 mb-0.5 flex-wrap">
              <span className="text-[10px] font-mono text-[var(--color-text-disabled)]">
                {ev.evidenceId}
              </span>
              <Badge
                variant="outline"
                className="text-[9px] py-0 px-1.5"
                style={{ borderColor: config.color + "40", color: config.color }}
              >
                {config.label}
              </Badge>
              {ev.confidence !== undefined && <ConfidenceBadge value={ev.confidence} />}
            </div>
            <p className="text-xs font-medium text-[var(--color-text-primary)] line-clamp-1 group-hover:text-[var(--color-brand-400)] transition-colors">
              {ev.evidenceTitle}
            </p>
            <p className="text-[10px] text-[var(--color-text-disabled)] mt-0.5">{ev.description}</p>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <Avatar name={ev.researcher.name} size="xs" />
            <span className="text-[10px] text-[var(--color-text-disabled)] whitespace-nowrap">
              {formatDate(ev.timestamp)}
            </span>
          </div>
        </div>
      </div>
    </motion.div>
  );
}
