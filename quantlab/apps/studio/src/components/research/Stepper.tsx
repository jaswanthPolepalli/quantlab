"use client";

import { motion, useReducedMotion } from "framer-motion";
import { Check, Lock } from "lucide-react";
import { cn } from "@/lib/utils";
import { useResearchStore } from "@/lib/store/research";
import type { JourneyStep, JourneyStepConfig } from "@/types/research";

export const JOURNEY_STEPS: JourneyStepConfig[] = [
  { id: "hypothesis", label: "Hypothesis", description: "Define research question", icon: "💡", order: 0 },
  { id: "experiment", label: "Experiment", description: "Configure backtest", icon: "⚗️", order: 1 },
  { id: "qualification", label: "Qualification", description: "Dataset review", icon: "🔍", order: 2 },
  { id: "execution", label: "Execution", description: "Run & monitor", icon: "▶", order: 3 },
  { id: "evidence", label: "Evidence", description: "Review findings", icon: "📋", order: 4 },
  { id: "validation", label: "Validation", description: "Peer review", icon: "✔", order: 5 },
  { id: "report", label: "Report", description: "Publish results", icon: "📄", order: 6 },
];

interface StepperProps {
  className?: string;
  compact?: boolean;
}

export function Stepper({ className, compact = false }: StepperProps) {
  const { currentStep, completedSteps, isStepAccessible, goToStep } =
    useResearchStore();
  const shouldReduceMotion = useReducedMotion();

  const currentIdx = JOURNEY_STEPS.findIndex((s) => s.id === currentStep);

  return (
    <nav
      aria-label="Research journey steps"
      className={cn("flex items-start", compact ? "gap-1" : "gap-0", className)}
    >
      {JOURNEY_STEPS.map((step, idx) => {
        const isCompleted = completedSteps.includes(step.id);
        const isCurrent = step.id === currentStep;
        const isAccessible = isStepAccessible(step.id);
        const isLocked = !isAccessible;

        return (
          <div key={step.id} className="flex items-center flex-1 min-w-0">
            {/* Step button */}
            <button
              onClick={() => isAccessible && goToStep(step.id as JourneyStep)}
              disabled={isLocked}
              aria-current={isCurrent ? "step" : undefined}
              aria-label={`${step.label}: ${step.description}`}
              className={cn(
                "group flex flex-col items-center gap-1.5 min-w-0 transition-all duration-200",
                compact ? "flex-row gap-2" : "flex-col",
                isLocked
                  ? "cursor-not-allowed opacity-40"
                  : "cursor-pointer hover:opacity-90"
              )}
            >
              {/* Circle */}
              <div className="relative flex-shrink-0">
                <motion.div
                  className={cn(
                    "flex items-center justify-center rounded-full border-2 transition-all duration-300",
                    compact ? "h-7 w-7 text-xs" : "h-9 w-9 text-sm",
                    isCompleted
                      ? "border-[var(--color-success)] bg-[var(--color-success)] text-white"
                      : isCurrent
                      ? "border-[var(--color-brand-400)] bg-[var(--color-brand-500)]/20 text-[var(--color-brand-300)]"
                      : isLocked
                      ? "border-[var(--color-border)] bg-transparent text-[var(--color-text-disabled)]"
                      : "border-[var(--color-border)] bg-[var(--color-surface-2)] text-[var(--color-text-secondary)] group-hover:border-[var(--color-brand-500)]/60"
                  )}
                  whileHover={!isLocked && !shouldReduceMotion ? { scale: 1.05 } : {}}
                  whileTap={!isLocked && !shouldReduceMotion ? { scale: 0.95 } : {}}
                >
                  {isCompleted ? (
                    <Check size={compact ? 12 : 14} strokeWidth={2.5} />
                  ) : isLocked ? (
                    <Lock size={compact ? 10 : 12} />
                  ) : (
                    <span className="font-bold">{idx + 1}</span>
                  )}
                </motion.div>
                {isCurrent && !shouldReduceMotion && (
                  <motion.div
                    className="absolute inset-0 rounded-full border-2 border-[var(--color-brand-400)]"
                    animate={{ scale: [1, 1.3, 1], opacity: [1, 0, 0] }}
                    transition={{ duration: 2, repeat: Infinity, ease: "easeOut" }}
                    aria-hidden="true"
                  />
                )}
              </div>

              {/* Label */}
              {!compact && (
                <div className="text-center max-w-[80px]">
                  <p
                    className={cn(
                      "text-[11px] font-semibold leading-tight",
                      isCurrent
                        ? "text-[var(--color-brand-300)]"
                        : isCompleted
                        ? "text-[var(--color-text-primary)]"
                        : "text-[var(--color-text-tertiary)]"
                    )}
                  >
                    {step.label}
                  </p>
                  <p className="text-[9px] text-[var(--color-text-disabled)] mt-0.5 leading-tight hidden sm:block">
                    {step.description}
                  </p>
                </div>
              )}

              {compact && (
                <span
                  className={cn(
                    "text-xs font-medium",
                    isCurrent
                      ? "text-[var(--color-brand-300)]"
                      : isCompleted
                      ? "text-[var(--color-text-primary)]"
                      : "text-[var(--color-text-tertiary)]"
                  )}
                >
                  {step.label}
                </span>
              )}
            </button>

            {/* Connector line */}
            {idx < JOURNEY_STEPS.length - 1 && (
              <div className="flex-1 mx-2 relative">
                <div className="h-px bg-[var(--color-border)]" />
                {isCompleted && (
                  <motion.div
                    className="absolute inset-0 h-px bg-[var(--color-success)]"
                    initial={{ scaleX: 0 }}
                    animate={{ scaleX: 1 }}
                    transition={{ duration: 0.4, ease: "easeOut" }}
                    style={{ transformOrigin: "left" }}
                  />
                )}
                {isCurrent && idx === currentIdx - 1 && (
                  <motion.div
                    className="absolute inset-0 h-px bg-[var(--color-brand-400)]/50"
                    initial={{ scaleX: 0 }}
                    animate={{ scaleX: 1 }}
                    transition={{ duration: 0.3 }}
                    style={{ transformOrigin: "left" }}
                  />
                )}
              </div>
            )}
          </div>
        );
      })}
    </nav>
  );
}
