"use client";

import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import { Check, Loader2, Clock, AlertCircle } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatDateTime } from "@/lib/utils";
import type { LifecycleEvent } from "@/types/research";

interface ProgressTimelineProps {
  events: LifecycleEvent[];
  className?: string;
}

function StatusIcon({
  isCompleted,
  isActive,
  isFailed,
}: {
  isCompleted: boolean;
  isActive: boolean;
  isFailed: boolean;
}) {
  if (isFailed) return <AlertCircle size={14} className="text-[var(--color-error)]" />;
  if (isCompleted) return <Check size={14} className="text-white" strokeWidth={2.5} />;
  if (isActive)
    return (
      <Loader2 size={14} className="text-[var(--color-brand-300)] animate-spin" />
    );
  return <Clock size={12} className="text-[var(--color-text-disabled)]" />;
}

export function ProgressTimeline({ events, className }: ProgressTimelineProps) {
  const shouldReduceMotion = useReducedMotion();
  const completedCount = events.filter((e) => e.isCompleted).length;

  return (
    <div className={cn("relative", className)}>
      {/* Vertical track */}
      <div className="absolute left-4 top-4 bottom-4 w-px bg-[var(--color-border-subtle)]" aria-hidden="true" />

      {/* Completion fill */}
      <AnimatePresence>
        {completedCount > 0 && (
          <motion.div
            key="fill"
            className="absolute left-4 top-4 w-px bg-[var(--color-success)]"
            initial={{ height: 0 }}
            animate={{
              height: `${
                ((completedCount - 0.5) / Math.max(events.length - 1, 1)) * 100
              }%`,
            }}
            transition={{ duration: shouldReduceMotion ? 0 : 0.6, ease: "easeOut" }}
            style={{ transformOrigin: "top" }}
            aria-hidden="true"
          />
        )}
      </AnimatePresence>

      <ul className="space-y-0" aria-label="Execution timeline">
        {events.map((event, idx) => {
          const isFailed = event.status === "failed";
          const isActive = event.isActive;
          const isCompleted = event.isCompleted;
          const isPending = !isActive && !isCompleted && !isFailed;

          const statusText = isCompleted
            ? "Completed"
            : isActive
            ? "In progress"
            : isFailed
            ? "Failed"
            : "Pending";

          return (
            <motion.li
              key={event.id}
              initial={{ opacity: 0, x: shouldReduceMotion ? 0 : -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: shouldReduceMotion ? 0 : idx * 0.06, duration: shouldReduceMotion ? 0 : 0.25 }}
              className="relative flex gap-4 pb-6 last:pb-0"
              aria-label={`${event.label}: ${statusText}`}
            >
              {/* Status bubble */}
              <div
                className={cn(
                  "relative z-10 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 transition-all duration-400",
                  isCompleted
                    ? "border-[var(--color-success)] bg-[var(--color-success)]"
                    : isActive
                    ? "border-[var(--color-brand-400)] bg-[var(--color-brand-500)]/20"
                    : isFailed
                    ? "border-[var(--color-error)] bg-[var(--color-error)]/10"
                    : "border-[var(--color-border)] bg-[var(--color-surface-2)]"
                )}
                aria-hidden="true"
              >
                {isActive && !shouldReduceMotion && (
                  <motion.div
                    className="absolute inset-0 rounded-full border-2 border-[var(--color-brand-400)]"
                    animate={{ scale: [1, 1.5, 1], opacity: [0.8, 0, 0] }}
                    transition={{ duration: 1.5, repeat: Infinity }}
                    aria-hidden="true"
                  />
                )}
                <StatusIcon
                  isCompleted={isCompleted}
                  isActive={isActive}
                  isFailed={isFailed}
                />
              </div>

              {/* Content */}
              <div className="flex-1 min-w-0 pt-0.5">
                <div className="flex items-center gap-2 flex-wrap">
                  <span
                    className={cn(
                      "text-sm font-semibold",
                      isCompleted
                        ? "text-[var(--color-text-primary)]"
                        : isActive
                        ? "text-[var(--color-brand-300)]"
                        : "text-[var(--color-text-tertiary)]"
                    )}
                  >
                    {event.label}
                  </span>
                  {event.durationMs && isCompleted && (
                    <span className="text-[10px] text-[var(--color-text-disabled)] tabular-nums">
                      {(event.durationMs / 1000).toFixed(1)}s
                    </span>
                  )}
                  {isActive && (
                    shouldReduceMotion ? (
                      <span className="text-[10px] text-[var(--color-brand-400)]" aria-live="polite">
                        In progress…
                      </span>
                    ) : (
                      <motion.span
                        className="text-[10px] text-[var(--color-brand-400)]"
                        animate={{ opacity: [1, 0.4, 1] }}
                        transition={{ duration: 1.2, repeat: Infinity }}
                        aria-live="polite"
                      >
                        In progress…
                      </motion.span>
                    )
                  )}
                </div>
                {event.description && (
                  <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5 leading-relaxed">
                    {event.description}
                  </p>
                )}
                {event.timestamp && (isCompleted || isActive) && (
                  <p className="text-[10px] text-[var(--color-text-disabled)] mt-1 tabular-nums font-mono">
                    <time dateTime={event.timestamp}>{formatDateTime(event.timestamp)}</time>
                  </p>
                )}
                {isPending && (
                  <p className="text-[10px] text-[var(--color-text-disabled)] mt-0.5">
                    Pending
                  </p>
                )}
              </div>
            </motion.li>
          );
        })}
      </ul>
    </div>
  );
}
