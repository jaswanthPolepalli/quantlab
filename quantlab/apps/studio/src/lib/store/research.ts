/**
 * Research Journey Zustand Store
 * Manages the complete multi-step wizard state with persistence.
 */

import { create } from "zustand";
import { persist, subscribeWithSelector } from "zustand/middleware";
import type {
  ResearchJourneyState,
  JourneyStep,
  Hypothesis,
  ExperimentConfig,
  DatasetQualification,
  ExperimentExecution,
  EvidenceReview,
  ValidationReview,
  ResearchReport,
  LogEntry,
} from "@/types/research";

const STEP_ORDER: JourneyStep[] = [
  "hypothesis",
  "experiment",
  "qualification",
  "execution",
  "evidence",
  "validation",
  "report",
];

interface ResearchJourneyActions {
  // Step navigation
  goToStep: (step: JourneyStep) => void;
  goNext: () => void;
  goPrevious: () => void;
  markStepComplete: (step: JourneyStep) => void;
  canGoNext: () => boolean;
  canGoPrevious: () => boolean;
  getStepIndex: (step: JourneyStep) => number;
  isStepAccessible: (step: JourneyStep) => boolean;

  // Data setters
  setHypothesis: (h: Partial<Hypothesis> | null) => void;
  setExperimentConfig: (c: Partial<ExperimentConfig> | null) => void;
  setQualification: (q: DatasetQualification | null) => void;
  setExecution: (e: ExperimentExecution | null) => void;
  appendLog: (entry: LogEntry) => void;
  setEvidenceReviews: (reviews: EvidenceReview[]) => void;
  setValidationReview: (review: ValidationReview | null) => void;
  setReport: (report: Partial<ResearchReport> | null) => void;

  // Journey lifecycle
  startNewJourney: () => void;
  loadJourney: (hypothesisId: string) => void;
  resetJourney: () => void;

  // UI state
  isJourneyActive: boolean;
  setJourneyActive: (active: boolean) => void;
  lastSavedAt: string | null;
  setLastSavedAt: (ts: string) => void;
}

type ResearchStore = ResearchJourneyState & ResearchJourneyActions;

const INITIAL_STATE: ResearchJourneyState = {
  currentStep: "hypothesis",
  completedSteps: [],
  hypothesis: null,
  experimentConfig: null,
  qualification: null,
  execution: null,
  evidenceReviews: [],
  validationReview: null,
  report: null,
};

export const useResearchStore = create<ResearchStore>()(
  subscribeWithSelector(
    persist(
      (set, get) => ({
        ...INITIAL_STATE,
        isJourneyActive: false,
        lastSavedAt: null,

        // ── Step Navigation ───────────────────────────────────────────────

        goToStep: (step) => {
          if (get().isStepAccessible(step)) {
            set({ currentStep: step });
          }
        },

        goNext: () => {
          const { currentStep } = get();
          const idx = STEP_ORDER.indexOf(currentStep);
          if (idx < STEP_ORDER.length - 1) {
            const next = STEP_ORDER[idx + 1]!;
            set({ currentStep: next });
          }
        },

        goPrevious: () => {
          const { currentStep } = get();
          const idx = STEP_ORDER.indexOf(currentStep);
          if (idx > 0) {
            set({ currentStep: STEP_ORDER[idx - 1]! });
          }
        },

        markStepComplete: (step) => {
          const { completedSteps } = get();
          if (!completedSteps.includes(step)) {
            set({ completedSteps: [...completedSteps, step] });
          }
        },

        canGoNext: () => {
          const { currentStep } = get();
          return STEP_ORDER.indexOf(currentStep) < STEP_ORDER.length - 1;
        },

        canGoPrevious: () => {
          const { currentStep } = get();
          return STEP_ORDER.indexOf(currentStep) > 0;
        },

        getStepIndex: (step) => STEP_ORDER.indexOf(step),

        isStepAccessible: (step) => {
          const { completedSteps, currentStep } = get();
          const stepIdx = STEP_ORDER.indexOf(step);
          const currentIdx = STEP_ORDER.indexOf(currentStep);
          // Always allow current and completed steps; allow one ahead of the furthest completed
          if (step === currentStep) return true;
          if (completedSteps.includes(step)) return true;
          const furthestCompleted = Math.max(
            -1,
            ...completedSteps.map((s) => STEP_ORDER.indexOf(s))
          );
          return stepIdx <= furthestCompleted + 1;
        },

        // ── Data Setters ──────────────────────────────────────────────────

        setHypothesis: (hypothesis) =>
          set({ hypothesis, lastSavedAt: new Date().toISOString() }),

        setExperimentConfig: (experimentConfig) =>
          set({ experimentConfig }),

        setQualification: (qualification) => set({ qualification }),

        setExecution: (execution) => set({ execution }),

        appendLog: (entry) =>
          set((s) => {
            if (!s.execution) return {};
            return {
              execution: {
                ...s.execution,
                logs: [...s.execution.logs, entry],
              },
            };
          }),

        setEvidenceReviews: (evidenceReviews) => set({ evidenceReviews }),

        setValidationReview: (validationReview) => set({ validationReview }),

        setReport: (report) => set({ report }),

        // ── Journey Lifecycle ─────────────────────────────────────────────

        startNewJourney: () =>
          set({
            ...INITIAL_STATE,
            currentStep: "hypothesis",
            isJourneyActive: true,
          }),

        loadJourney: (hypothesisId) => {
          // Rehydrate from an existing hypothesis ID (navigate to experiment step)
          set({
            isJourneyActive: true,
            hypothesis: { id: hypothesisId } as Partial<Hypothesis>,
            currentStep: "hypothesis",
            completedSteps: [],
          });
        },

        resetJourney: () =>
          set({ ...INITIAL_STATE, isJourneyActive: false, lastSavedAt: null }),

        setJourneyActive: (isJourneyActive) => set({ isJourneyActive }),
        setLastSavedAt: (lastSavedAt) => set({ lastSavedAt }),
      }),
      {
        name: "quantlab-research-journey",
        partialize: (s) => ({
          currentStep: s.currentStep,
          completedSteps: s.completedSteps,
          hypothesis: s.hypothesis,
          experimentConfig: s.experimentConfig,
          qualification: s.qualification,
          isJourneyActive: s.isJourneyActive,
          lastSavedAt: s.lastSavedAt,
        }),
      }
    )
  )
);

// ── Selectors ────────────────────────────────────────────────────────────────

export const selectCurrentStepIndex = (s: ResearchStore) =>
  STEP_ORDER.indexOf(s.currentStep);

export const selectStepOrder = () => STEP_ORDER;

export const selectIsStepComplete = (step: JourneyStep) => (s: ResearchStore) =>
  s.completedSteps.includes(step);
