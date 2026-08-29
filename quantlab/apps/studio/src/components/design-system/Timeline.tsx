import { cn } from "@/lib/utils";
import { formatRelativeTime } from "@/lib/utils";
import { Avatar } from "./Avatar";
import type { ActivityItem } from "@/types";

interface TimelineProps {
  items: ActivityItem[];
  className?: string;
}

const ACTIVITY_ICON_MAP: Record<string, string> = {
  experiment_created: "🧪",
  experiment_completed: "✅",
  evidence_added: "📋",
  validation_started: "🔍",
  validation_completed: "✔️",
  knowledge_created: "💡",
  report_published: "📄",
  dataset_updated: "🗄️",
};

export function Timeline({ items, className }: TimelineProps) {
  if (items.length === 0) {
    return (
      <div className="py-8 text-center text-xs text-[var(--color-text-tertiary)]">
        No activity yet.
      </div>
    );
  }

  return (
    <div className={cn("relative", className)}>
      <div className="absolute left-5 top-0 bottom-0 w-px bg-[var(--color-border-subtle)]" aria-hidden="true" />
      <ul className="space-y-0" aria-label="Recent activity">
        {items.map((item, index) => (
          <li key={item.id} className="relative flex gap-3 pb-5 last:pb-0">
            {/* Icon bubble */}
            <div
              className="relative z-10 flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-[var(--color-surface-2)] border border-[var(--color-border)] text-sm"
              aria-hidden="true"
            >
              {ACTIVITY_ICON_MAP[item.type] ?? "•"}
            </div>

            <div className="flex-1 min-w-0 pt-1.5">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-xs font-medium text-[var(--color-text-primary)]">
                  {item.title}
                </span>
                <span className="text-[10px] text-[var(--color-text-tertiary)] tabular-nums">
                  {formatRelativeTime(item.timestamp)}
                </span>
              </div>
              <p className="text-xs text-[var(--color-text-secondary)] mt-0.5 truncate">
                {item.description}
              </p>
              <div className="flex items-center gap-1.5 mt-1.5">
                <Avatar name={item.researcher.name} size="xs" />
                <span className="text-[10px] text-[var(--color-text-tertiary)]">
                  {item.researcher.name}
                </span>
                <span className="text-[10px] text-[var(--color-text-disabled)]">
                  · {item.entityId}
                </span>
              </div>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
