"use client";

import { GitCommit, Plus, Edit, Shield, BookOpen } from "lucide-react";
import { Avatar } from "@/components/design-system/Avatar";
import { Badge } from "@/components/design-system/Badge";
import { formatDateTime, cn } from "@/lib/utils";
import type { EvidenceVersion } from "@/types/evidence";

interface VersionHistoryProps {
  versions: EvidenceVersion[];
  className?: string;
}

const CHANGE_TYPE_CONFIG: Record<
  EvidenceVersion["changeType"],
  { icon: React.ReactNode; label: string; variant: string }
> = {
  created: { icon: <Plus size={10} />, label: "Created", variant: "success" },
  updated: { icon: <Edit size={10} />, label: "Updated", variant: "brand" },
  validated: { icon: <Shield size={10} />, label: "Validated", variant: "info" },
  extended: { icon: <BookOpen size={10} />, label: "Extended", variant: "warning" },
  retracted: { icon: <GitCommit size={10} />, label: "Retracted", variant: "error" },
};

export function VersionHistory({ versions, className }: VersionHistoryProps) {
  const sorted = [...versions].sort((a, b) => b.version - a.version);

  if (sorted.length === 0) {
    return (
      <div className="py-12 text-center text-xs text-[var(--color-text-disabled)]">
        No version history available
      </div>
    );
  }

  return (
    <div className={cn("space-y-0", className)} role="list" aria-label="Version history">
      {sorted.map((v, i) => {
        const config = CHANGE_TYPE_CONFIG[v.changeType];
        const isLatest = i === 0;

        return (
          <div
            key={v.version}
            className="relative flex gap-3 pb-4"
            role="listitem"
            aria-label={`Version ${v.version}: ${config.label}`}
          >
            {/* Timeline spine */}
            {i < sorted.length - 1 && (
              <div className="absolute left-4 top-8 bottom-0 w-px bg-[var(--color-border-subtle)]" />
            )}

            {/* Icon dot */}
            <div
              className={cn(
                "relative z-10 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 text-[var(--color-text-primary)]",
                isLatest
                  ? "border-[var(--color-brand-400)] bg-[var(--color-brand-500)]/20"
                  : "border-[var(--color-border)] bg-[var(--color-surface-2)]"
              )}
            >
              {config.icon}
            </div>

            {/* Content */}
            <div className="flex-1 min-w-0 pt-1">
              <div className="flex items-center gap-2 flex-wrap mb-1">
                <span className="text-xs font-semibold text-[var(--color-text-primary)]">
                  Version {v.version}
                </span>
                <Badge variant={config.variant as any} className="text-[9px] py-0 px-1.5 h-4">
                  {config.label}
                </Badge>
                {isLatest && (
                  <Badge variant="brand" className="text-[9px] py-0 px-1.5 h-4">
                    Latest
                  </Badge>
                )}
                {v.confidenceDelta !== undefined && (
                  <span
                    className={cn(
                      "text-[10px] font-mono font-medium",
                      v.confidenceDelta > 0 ? "text-[var(--color-success)]" : "text-[var(--color-error)]"
                    )}
                  >
                    {v.confidenceDelta > 0 ? "+" : ""}
                    {Math.round(v.confidenceDelta * 100)}%
                  </span>
                )}
              </div>

              <p className="text-xs text-[var(--color-text-secondary)] mb-1.5">{v.changeSummary}</p>

              <div className="flex items-center gap-2">
                <Avatar name={v.author.name} size="xs" />
                <span className="text-[10px] text-[var(--color-text-disabled)]">{v.author.name}</span>
                <span className="text-[var(--color-border)]">·</span>
                <span className="text-[10px] font-mono text-[var(--color-text-disabled)]">
                  {formatDateTime(v.createdAt)}
                </span>
              </div>

              {/* Checksum */}
              <div className="mt-1.5">
                <code className="text-[9px] font-mono text-[var(--color-text-disabled)] opacity-60">
                  {v.checksum.slice(0, 16)}…
                </code>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
