"use client";

import { motion, AnimatePresence } from "framer-motion";
import { X, TrendingUp, TrendingDown, BookOpen, FlaskConical, ShieldCheck, Lightbulb, ChevronRight } from "lucide-react";
import { cn, formatDate, formatPercent } from "@/lib/utils";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { ProgressRing } from "@/components/design-system/ProgressRing";
import { Button } from "@/components/design-system/Button";
import { ResearchProgramBadge } from "./ResearchProgramBadge";
import { ConfidenceTimeline } from "./ConfidenceTimeline";
import { RecommendationPanel } from "./RecommendationPanel";
import type { KnowledgeEntity, ResearchProgram, KnowledgeHypothesis } from "@/types/knowledge";

interface KnowledgeSummaryPanelProps {
  knowledge: KnowledgeEntity | null;
  program?: ResearchProgram | undefined;
  hypotheses?: KnowledgeHypothesis[] | undefined;
  onClose?: (() => void) | undefined;
  onViewDetail?: ((id: string) => void) | undefined;
  className?: string | undefined;
}

const CONFIDENCE_COLOR = (c: number) =>
  c >= 0.85 ? "oklch(0.65 0.18 150)" : c >= 0.65 ? "oklch(0.62 0.18 240)" : "oklch(0.72 0.18 70)";

export function KnowledgeSummaryPanel({
  knowledge,
  program,
  hypotheses = [],
  onClose,
  onViewDetail,
  className,
}: KnowledgeSummaryPanelProps) {
  return (
    <AnimatePresence>
      {knowledge && (
        <motion.aside
          key={knowledge.id}
          initial={{ opacity: 0, x: 24 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: 24 }}
          transition={{ duration: 0.2 }}
          className={cn(
            "w-[360px] shrink-0 flex flex-col border-l border-[var(--color-border)] bg-[var(--color-surface-1)] overflow-y-auto",
            className
          )}
          role="complementary"
          aria-label={`Detail: ${knowledge.title}`}
        >
          {/* Header */}
          <div className="sticky top-0 z-10 bg-[var(--color-surface-1)] border-b border-[var(--color-border-subtle)] px-4 py-3 flex items-start gap-3">
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-1.5 mb-1 flex-wrap">
                <span className="text-[10px] font-mono text-[var(--color-text-tertiary)]">{knowledge.id}</span>
                <StatusBadge status={knowledge.status} />
              </div>
              <h2 className="text-sm font-semibold text-[var(--color-text-primary)] leading-snug">
                {knowledge.title}
              </h2>
            </div>
            <div className="flex items-center gap-1 shrink-0">
              <ProgressRing
                value={knowledge.confidence}
                size={40}
                strokeWidth={3.5}
                label={`${Math.round(knowledge.confidence * 100)}%`}
                color={CONFIDENCE_COLOR(knowledge.confidence)}
              />
              {onClose && (
                <Button
                  variant="ghost"
                  size="icon-sm"
                  onClick={onClose}
                  aria-label="Close panel"
                >
                  <X size={14} />
                </Button>
              )}
            </div>
          </div>

          {/* Body */}
          <div className="flex-1 overflow-y-auto">
            {/* Summary */}
            <section className="p-4 border-b border-[var(--color-border-subtle)]" aria-labelledby="summary-heading">
              <h3 id="summary-heading" className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-2">
                Summary
              </h3>
              <p className="text-[12px] text-[var(--color-text-secondary)] leading-relaxed">
                {knowledge.summary}
              </p>
            </section>

            {/* Program */}
            {program && (
              <div className="px-4 py-3 border-b border-[var(--color-border-subtle)] flex items-center gap-2">
                <span className="text-[10px] text-[var(--color-text-tertiary)]">Program</span>
                <ResearchProgramBadge program={program} size="sm" />
              </div>
            )}

            {/* Evidence counts */}
            <section className="px-4 py-3 border-b border-[var(--color-border-subtle)]" aria-labelledby="evidence-heading">
              <h3 id="evidence-heading" className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-2">
                Evidence
              </h3>
              <div className="flex gap-6">
                <div className="flex items-center gap-1.5">
                  <TrendingUp size={14} className="text-[var(--color-success)]" />
                  <span className="text-sm font-semibold text-[var(--color-text-primary)]">
                    {knowledge.supportingEvidence.length}
                  </span>
                  <span className="text-[11px] text-[var(--color-text-tertiary)]">supporting</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <TrendingDown size={14} className="text-[var(--color-error)]" />
                  <span className="text-sm font-semibold text-[var(--color-text-primary)]">
                    {knowledge.contradictingEvidence.length + knowledge.contradictingHypotheses.length}
                  </span>
                  <span className="text-[11px] text-[var(--color-text-tertiary)]">contradicting</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <BookOpen size={14} className="text-[var(--color-text-tertiary)]" />
                  <span className="text-sm font-semibold text-[var(--color-text-primary)]">
                    {knowledge.citations}
                  </span>
                  <span className="text-[11px] text-[var(--color-text-tertiary)]">citations</span>
                </div>
              </div>
            </section>

            {/* Supporting hypotheses */}
            {hypotheses.filter(h => knowledge.supportingHypotheses.includes(h.id)).length > 0 && (
              <section className="px-4 py-3 border-b border-[var(--color-border-subtle)]" aria-labelledby="supporting-hyp-heading">
                <h3 id="supporting-hyp-heading" className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-2 flex items-center gap-1">
                  <TrendingUp size={11} className="text-[var(--color-success)]" />
                  Supporting Hypotheses
                </h3>
                <ul className="space-y-1.5" aria-label="Supporting hypotheses">
                  {hypotheses
                    .filter(h => knowledge.supportingHypotheses.includes(h.id))
                    .map(h => (
                      <li key={h.id} className="flex items-start gap-1.5 text-[11px]">
                        <span className="mt-0.5 h-1.5 w-1.5 rounded-full bg-[var(--color-success)] shrink-0" />
                        <span className="text-[var(--color-text-secondary)] leading-snug">{h.title}</span>
                      </li>
                    ))}
                </ul>
              </section>
            )}

            {/* Contradicting hypotheses */}
            {hypotheses.filter(h => knowledge.contradictingHypotheses.includes(h.id)).length > 0 && (
              <section className="px-4 py-3 border-b border-[var(--color-border-subtle)]" aria-labelledby="contradicting-hyp-heading">
                <h3 id="contradicting-hyp-heading" className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-2 flex items-center gap-1">
                  <TrendingDown size={11} className="text-[var(--color-error)]" />
                  Contradicting Hypotheses
                </h3>
                <ul className="space-y-1.5" aria-label="Contradicting hypotheses">
                  {hypotheses
                    .filter(h => knowledge.contradictingHypotheses.includes(h.id))
                    .map(h => (
                      <li key={h.id} className="flex items-start gap-1.5 text-[11px]">
                        <span className="mt-0.5 h-1.5 w-1.5 rounded-full bg-[var(--color-error)] shrink-0" />
                        <span className="text-[var(--color-text-secondary)] leading-snug">{h.title}</span>
                      </li>
                    ))}
                </ul>
              </section>
            )}

            {/* Confidence timeline */}
            <section className="px-4 py-3 border-b border-[var(--color-border-subtle)]" aria-labelledby="confidence-timeline-heading">
              <h3 id="confidence-timeline-heading" className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-3">
                Confidence Evolution
              </h3>
              <ConfidenceTimeline data={knowledge.confidenceHistory} compact />
            </section>

            {/* Validation history */}
            {knowledge.validationHistory.length > 0 && (
              <section className="px-4 py-3 border-b border-[var(--color-border-subtle)]" aria-labelledby="validation-heading">
                <h3 id="validation-heading" className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-2 flex items-center gap-1">
                  <ShieldCheck size={11} />
                  Validation History
                </h3>
                <ul className="space-y-2" aria-label="Validation events">
                  {knowledge.validationHistory.map((v, i) => (
                    <li key={v.id} className="flex items-start gap-2 text-[11px]">
                      <span
                        className={cn(
                          "mt-0.5 h-2 w-2 rounded-full shrink-0",
                          v.outcome === "passed"
                            ? "bg-[var(--color-success)]"
                            : v.outcome === "failed"
                            ? "bg-[var(--color-error)]"
                            : "bg-[var(--color-warning)]"
                        )}
                        aria-label={v.outcome}
                      />
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-[var(--color-text-primary)] font-medium capitalize">
                            {v.type.replace(/_/g, " ")}
                          </span>
                          <span className="text-[var(--color-text-disabled)] text-[10px] whitespace-nowrap">
                            {formatDate(v.date, "MMM d")}
                          </span>
                        </div>
                        <p className="text-[var(--color-text-tertiary)] leading-snug mt-0.5">{v.notes}</p>
                        <span className={cn(
                          "text-[10px] font-medium",
                          v.confidenceDelta > 0 ? "text-[var(--color-success)]" : "text-[var(--color-error)]"
                        )}>
                          {v.confidenceDelta > 0 ? "+" : ""}{(v.confidenceDelta * 100).toFixed(0)}% confidence
                        </span>
                      </div>
                    </li>
                  ))}
                </ul>
              </section>
            )}

            {/* Tags */}
            <div className="px-4 py-3 border-b border-[var(--color-border-subtle)]">
              <div className="flex flex-wrap gap-1.5" aria-label="Tags">
                {knowledge.tags.map(tag => (
                  <Badge key={tag} variant="outline" className="text-[10px] py-0 px-1.5">
                    {tag}
                  </Badge>
                ))}
              </div>
            </div>

            {/* Recommendations */}
            {knowledge.recommendations.length > 0 && (
              <section className="px-4 py-3 border-b border-[var(--color-border-subtle)]" aria-labelledby="recs-heading">
                <h3 id="recs-heading" className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-2 flex items-center gap-1">
                  <Lightbulb size={11} />
                  Recommendations
                </h3>
                <RecommendationPanel recommendations={knowledge.recommendations} compact />
              </section>
            )}
          </div>

          {/* Footer CTA */}
          {onViewDetail && (
            <div className="sticky bottom-0 border-t border-[var(--color-border)] px-4 py-3 bg-[var(--color-surface-1)]">
              <Button
                variant="primary"
                size="sm"
                className="w-full"
                onClick={() => onViewDetail(knowledge.id)}
                aria-label={`View full detail for ${knowledge.title}`}
              >
                View Full Detail
                <ChevronRight size={14} />
              </Button>
            </div>
          )}
        </motion.aside>
      )}
    </AnimatePresence>
  );
}
