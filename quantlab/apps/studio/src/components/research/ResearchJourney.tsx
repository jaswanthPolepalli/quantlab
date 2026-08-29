"use client";

import { useEffect, useRef } from "react";
import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import { Save, Clock, RotateCcw, X, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Card, Badge } from "@/components/design-system";
import { Stepper } from "./Stepper";
import { HypothesisWorkspace } from "./steps/HypothesisWorkspace";
import { ExperimentBuilder } from "./steps/ExperimentBuilder";
import { DatasetQualificationReview } from "./steps/DatasetQualification";
import { ExperimentExecutionView } from "./steps/ExperimentExecution";
import { EvidenceReviewView } from "./steps/EvidenceReview";
import { ValidationReviewView } from "./steps/ValidationReview";
import { ResearchReportView } from "./steps/ResearchReport";
import { useResearchStore } from "@/lib/store/research";
import type { JourneyStep } from "@/types/research";
import { formatRelativeTime } from "@/lib/utils";

const STEP_COMPONENTS: Record<JourneyStep, React.ComponentType> = {
  hypothesis: HypothesisWorkspace,
  experiment: ExperimentBuilder,
  qualification: DatasetQualificationReview,
  execution: ExperimentExecutionView,
  evidence: EvidenceReviewView,
  validation: ValidationReviewView,
  report: ResearchReportView,
};

const STEP_LABELS: Record<JourneyStep, string> = {
  hypothesis: "Hypothesis Workspace",
  experiment: "Experiment Builder",
  qualification: "Dataset Qualification",
  execution: "Experiment Execution",
  evidence: "Evidence Review",
  validation: "Validation Review",
  report: "Research Report",
};

interface ResearchJourneyProps {
  onClose?: () => void;
}

export function ResearchJourney({ onClose }: ResearchJourneyProps) {
  const {
    currentStep,
    completedSteps,
    lastSavedAt,
    hypothesis,
    resetJourney,
    isJourneyActive,
  } = useResearchStore();

  const shouldReduceMotion = useReducedMotion();
  const closeButtonRef = useRef<HTMLButtonElement>(null);
  const StepComponent = STEP_COMPONENTS[currentStep];
  const progress = Math.round((completedSteps.length / 7) * 100);

  // Keyboard shortcut: Escape to close
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape" && onClose) onClose();
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [onClose]);

  return (
    <div className="flex flex-col h-full">
      {/* Journey toolbar */}
      <div className="shrink-0 border-b border-[var(--color-border)] bg-[var(--color-surface-1)]">
        <div className="flex items-center gap-4 px-6 py-3">
          {/* Title + breadcrumb */}
          <nav aria-label="Research journey breadcrumb" className="flex items-center gap-2 min-w-0">
            <span className="text-xs font-semibold text-[var(--color-text-tertiary)] whitespace-nowrap">Research Journey</span>
            <ChevronRight size={12} className="text-[var(--color-text-disabled)] shrink-0" aria-hidden="true" />
            <span className="text-xs font-semibold text-[var(--color-brand-300)] truncate" aria-current="page">
              {STEP_LABELS[currentStep]}
            </span>
            {hypothesis?.title && (
              <>
                <ChevronRight size={12} className="text-[var(--color-text-disabled)] shrink-0" aria-hidden="true" />
                <span className="text-xs text-[var(--color-text-tertiary)] truncate max-w-[200px]">
                  {hypothesis.title}
                </span>
              </>
            )}
          </nav>

          <div className="flex items-center gap-3 ml-auto shrink-0">
            {/* Progress */}
            <div className="flex items-center gap-2 hidden sm:flex" aria-hidden="true">
              <div className="h-1.5 w-24 rounded-full bg-[var(--color-border)]">
                <motion.div
                  className="h-full rounded-full bg-[var(--color-brand-400)]"
                  animate={{ width: `${progress}%` }}
                  transition={{ duration: shouldReduceMotion ? 0 : 0.5, ease: "easeOut" }}
                />
              </div>
              <span className="text-[10px] text-[var(--color-text-tertiary)] tabular-nums">{progress}%</span>
            </div>
            {/* SR-only progress announcement */}
            <span className="sr-only">{progress}% complete</span>

            {/* Auto-save indicator */}
            {lastSavedAt && (
              <div className="flex items-center gap-1 text-[10px] text-[var(--color-text-disabled)] hidden md:flex" aria-live="polite">
                <Save size={10} aria-hidden="true" />
                Saved {formatRelativeTime(lastSavedAt)}
              </div>
            )}

            {/* Reset */}
            <Button
              variant="ghost"
              size="icon-sm"
              onClick={resetJourney}
              aria-label="Reset journey"
              className="text-[var(--color-text-tertiary)]"
            >
              <RotateCcw size={13} aria-hidden="true" />
            </Button>

            {/* Close */}
            {onClose && (
              <Button
                ref={closeButtonRef}
                variant="ghost"
                size="icon-sm"
                onClick={onClose}
                aria-label="Close research journey (Escape)"
              >
                <X size={13} aria-hidden="true" />
              </Button>
            )}
          </div>
        </div>

        {/* Stepper */}
        <div className="px-6 pb-4 pt-1">
          <Stepper />
        </div>
      </div>

      {/* Step content */}
      <div className="flex-1 overflow-auto">
        <div className="p-6 min-h-full">
          <AnimatePresence mode="wait">
            <motion.div
              key={currentStep}
              initial={{ opacity: 0, x: shouldReduceMotion ? 0 : 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: shouldReduceMotion ? 0 : -20 }}
              transition={{ duration: shouldReduceMotion ? 0 : 0.22, ease: [0.4, 0, 0.2, 1] }}
              className="h-full"
            >
              <StepComponent />
            </motion.div>
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
}
