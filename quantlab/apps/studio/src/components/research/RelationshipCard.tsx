"use client";

import { motion } from "framer-motion";
import {
  ArrowUpRight,
  ArrowDownRight,
  Link2,
  GitBranch,
  Replace,
  FileText,
  FlaskConical,
  Lightbulb,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Badge } from "@/components/design-system";
import type { EvidenceRelationship } from "@/types/research";

const RELATIONSHIP_CONFIG = {
  supports: {
    label: "Supports",
    icon: ArrowUpRight,
    color: "text-[var(--color-success)]",
    bg: "bg-[var(--color-success)]/10",
    border: "border-[var(--color-success)]/30",
    badge: "success" as const,
  },
  contradicts: {
    label: "Contradicts",
    icon: ArrowDownRight,
    color: "text-[var(--color-error)]",
    bg: "bg-[var(--color-error)]/10",
    border: "border-[var(--color-error)]/30",
    badge: "error" as const,
  },
  extends: {
    label: "Extends",
    icon: GitBranch,
    color: "text-[var(--color-info)]",
    bg: "bg-[var(--color-info)]/10",
    border: "border-[var(--color-info)]/30",
    badge: "info" as const,
  },
  supersedes: {
    label: "Supersedes",
    icon: Replace,
    color: "text-[var(--color-warning)]",
    bg: "bg-[var(--color-warning)]/10",
    border: "border-[var(--color-warning)]/30",
    badge: "warning" as const,
  },
  references: {
    label: "References",
    icon: Link2,
    color: "text-[var(--color-text-secondary)]",
    bg: "bg-[var(--color-surface-2)]",
    border: "border-[var(--color-border)]",
    badge: "default" as const,
  },
};

const TARGET_ICONS = {
  evidence: FileText,
  hypothesis: Lightbulb,
  experiment: FlaskConical,
};

interface RelationshipCardProps {
  relationship: EvidenceRelationship;
  index?: number;
  className?: string;
}

export function RelationshipCard({ relationship, index = 0, className }: RelationshipCardProps) {
  const config = RELATIONSHIP_CONFIG[relationship.type];
  const TargetIcon = TARGET_ICONS[relationship.targetType];
  const RelIcon = config.icon;
  const strengthPct = Math.round(relationship.strength * 100);

  return (
    <motion.div
      initial={{ opacity: 0, x: -12 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.08, duration: 0.25 }}
      className={cn(
        "rounded-[var(--radius-md)] border p-3 space-y-2",
        config.border,
        config.bg,
        className
      )}
    >
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <RelIcon size={14} className={cn("shrink-0", config.color)} />
          <div className="min-w-0">
            <div className="flex items-center gap-1.5 flex-wrap">
              <Badge variant={config.badge} className="text-[10px]">
                {config.label}
              </Badge>
              <span className="text-[10px] text-[var(--color-text-tertiary)] capitalize">
                {relationship.targetType}
              </span>
            </div>
            <p className="text-xs font-medium text-[var(--color-text-primary)] mt-0.5 truncate">
              {relationship.targetTitle}
            </p>
            <p className="text-[10px] font-mono text-[var(--color-text-tertiary)]">
              {relationship.targetId}
            </p>
          </div>
        </div>

        <div className="flex flex-col items-end gap-1 shrink-0">
          <TargetIcon size={12} className="text-[var(--color-text-tertiary)]" />
          <span className={cn("text-[11px] font-semibold tabular-nums", config.color)}>
            {strengthPct}%
          </span>
        </div>
      </div>

      {/* Strength bar */}
      <div className="h-0.5 rounded-full bg-[var(--color-border)]">
        <div
          className="h-full rounded-full transition-all duration-700"
          style={{ width: `${strengthPct}%`, background: `var(${config.color.replace("text-[var(", "").replace(")]", "")})` }}
        />
      </div>

      {relationship.note && (
        <p className="text-[10px] text-[var(--color-text-secondary)] italic leading-snug">
          "{relationship.note}"
        </p>
      )}
    </motion.div>
  );
}
