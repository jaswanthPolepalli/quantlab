"use client";

import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  ShieldCheck, AlertTriangle, CheckCircle2, XCircle, Clock,
  MessageSquare, ChevronDown, ChevronUp, User2, BookOpen,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Card, Badge } from "@/components/design-system";
import { ConfidenceIndicator } from "@/components/research/ConfidenceIndicator";
import { useResearchStore } from "@/lib/store/research";
import { validationReviewService } from "@/lib/mock/services.research";
import { MOCK_VALIDATION_REVIEWS, MOCK_HYPOTHESES } from "@/lib/mock/research";
import { RESEARCHERS } from "@/lib/mock/researchers";
import type { ValidationWarning } from "@/types/research";

const SEVERITY_CONFIG = {
  low: { color: "text-[var(--color-info)]", bg: "bg-[var(--color-info)]/8", border: "border-[var(--color-info)]/20", badge: "info" as const },
  medium: { color: "text-[var(--color-warning)]", bg: "bg-[var(--color-warning)]/8", border: "border-[var(--color-warning)]/30", badge: "warning" as const },
  high: { color: "text-[var(--color-error)]", bg: "bg-[var(--color-error)]/8", border: "border-[var(--color-error)]/30", badge: "error" as const },
  critical: { color: "text-[var(--color-error)]", bg: "bg-[var(--color-error)]/12", border: "border-[var(--color-error)]/50", badge: "error" as const },
};

const OUTCOME_CONFIG = {
  approved: { label: "Approved", color: "text-[var(--color-success)]", badge: "success" as const, icon: CheckCircle2 },
  rejected: { label: "Rejected", color: "text-[var(--color-error)]", badge: "error" as const, icon: XCircle },
  needs_revision: { label: "Needs Revision", color: "text-[var(--color-warning)]", badge: "warning" as const, icon: AlertTriangle },
  pending: { label: "Pending Review", color: "text-[var(--color-text-secondary)]", badge: "outline" as const, icon: Clock },
};

function WarningCard({ warning, index }: { warning: ValidationWarning; index: number }) {
  const cfg = SEVERITY_CONFIG[warning.severity];
  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.06 }}
      className={cn("rounded-[var(--radius-md)] border p-3 space-y-1.5", cfg.border, cfg.bg)}
    >
      <div className="flex items-center gap-2 flex-wrap">
        <AlertTriangle size={13} className={cfg.color} />
        <span className={cn("text-xs font-semibold", cfg.color)}>{warning.category}</span>
        <Badge variant={cfg.badge} className="text-[9px]">{warning.severity}</Badge>
      </div>
      <p className="text-xs text-[var(--color-text-secondary)] leading-snug">{warning.message}</p>
      <div className="pt-1 border-t border-[var(--color-border-subtle)]">
        <p className="text-[10px] text-[var(--color-text-tertiary)]">
          <span className="font-semibold text-[var(--color-text-secondary)]">Recommendation: </span>
          {warning.recommendation}
        </p>
      </div>
    </motion.div>
  );
}

export function ValidationReviewView() {
  const { hypothesis, validationReview, setValidationReview, markStepComplete, goNext, goPrevious } = useResearchStore();
  const [reviewNotes, setReviewNotes] = useState(validationReview?.notes ?? "");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showNotes, setShowNotes] = useState(false);

  const { data: review } = useQuery({
    queryKey: ["validation-review", "EXP-2026-001"],
    queryFn: () => validationReviewService.getForExperiment("EXP-2026-001"),
    initialData: MOCK_VALIDATION_REVIEWS[0],
  });

  useEffect(() => {
    if (review) {
      setValidationReview(review);
      setReviewNotes(review.notes ?? "");
    }
  }, [review, setValidationReview]);

  const currentReview = validationReview ?? review ?? MOCK_VALIDATION_REVIEWS[0]!;
  const outcomeCfg = OUTCOME_CONFIG[currentReview.overallStatus];
  const OutcomeIcon = outcomeCfg.icon;

  const reviewer = RESEARCHERS.find((r) => r.id === currentReview.reviewedBy) ?? RESEARCHERS[1]!;
  const hyp = MOCK_HYPOTHESES.find((h) => h.id === (hypothesis?.id ?? "HYP-2026-001"));

  const warnBySeverity = {
    critical: currentReview.warnings.filter((w) => w.severity === "critical"),
    high: currentReview.warnings.filter((w) => w.severity === "high"),
    medium: currentReview.warnings.filter((w) => w.severity === "medium"),
    low: currentReview.warnings.filter((w) => w.severity === "low"),
  };

  const handleApprove = async () => {
    setIsSubmitting(true);
    const updated = await validationReviewService.approve(currentReview.id, reviewNotes);
    if (updated) setValidationReview(updated);
    setIsSubmitting(false);
    markStepComplete("validation");
    goNext();
  };

  const handleReject = async () => {
    setIsSubmitting(true);
    const updated = await validationReviewService.reject(currentReview.id, reviewNotes);
    if (updated) setValidationReview(updated);
    setIsSubmitting(false);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="space-y-5 max-w-3xl"
    >
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
          <ShieldCheck size={20} className="text-[var(--color-brand-400)]" />
          Validation Review
        </h2>
        <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
          Review statistical validation findings, warnings, and recommendations before publishing.
        </p>
      </div>

      {/* Outcome card */}
      <Card padding="lg" className="space-y-4">
        <div className="flex items-start gap-5">
          <div className={cn(
            "flex h-14 w-14 shrink-0 items-center justify-center rounded-full",
            currentReview.overallStatus === "approved" ? "bg-[var(--color-success)]/15" :
            currentReview.overallStatus === "rejected" ? "bg-[var(--color-error)]/15" :
            "bg-[var(--color-warning)]/15"
          )}>
            <OutcomeIcon size={26} className={outcomeCfg.color} />
          </div>
          <div className="flex-1">
            <div className="flex items-center gap-3 flex-wrap">
              <h3 className="text-lg font-bold text-[var(--color-text-primary)]">{outcomeCfg.label}</h3>
              <Badge variant={outcomeCfg.badge}>{currentReview.overallStatus.replace("_", " ")}</Badge>
            </div>
            {currentReview.reviewedAt && (
              <p className="text-xs text-[var(--color-text-tertiary)] mt-1">
                Reviewed on {new Date(currentReview.reviewedAt).toLocaleDateString()} by {reviewer.name}
              </p>
            )}
            {hyp && (
              <div className="mt-2 flex items-start gap-1.5">
                <BookOpen size={11} className="text-[var(--color-text-tertiary)] mt-0.5 shrink-0" />
                <p className="text-[11px] text-[var(--color-text-tertiary)] line-clamp-2 italic">
                  {hyp.title}
                </p>
              </div>
            )}
          </div>
          <div className="shrink-0">
            <ConfidenceIndicator score={currentReview.confidenceScore} size="md" />
          </div>
        </div>

        {/* Review notes */}
        {currentReview.notes && (
          <div className="rounded-[var(--radius-md)] bg-[var(--color-surface-2)] border border-[var(--color-border)] p-3">
            <p className="text-xs font-semibold text-[var(--color-text-secondary)] mb-1 flex items-center gap-1.5">
              <MessageSquare size={11} />
              Reviewer Notes
            </p>
            <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed italic">
              "{currentReview.notes}"
            </p>
            {currentReview.reviewedBy && (
              <p className="text-[10px] text-[var(--color-text-disabled)] mt-1.5">
                — {reviewer.name}, {reviewer.role}
              </p>
            )}
          </div>
        )}
      </Card>

      {/* Warnings */}
      {currentReview.warnings.length > 0 && (
        <Card padding="md" className="space-y-3">
          <div className="flex items-center gap-2">
            <AlertTriangle size={15} className="text-[var(--color-warning)]" />
            <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">
              Validation Warnings ({currentReview.warnings.length})
            </h3>
            <div className="flex gap-1.5 ml-auto">
              {Object.entries(warnBySeverity).filter(([, ws]) => ws.length > 0).map(([sev, ws]) => (
                <Badge key={sev} variant={SEVERITY_CONFIG[sev as keyof typeof SEVERITY_CONFIG].badge} className="text-[9px]">
                  {ws.length} {sev}
                </Badge>
              ))}
            </div>
          </div>
          <div className="space-y-2">
            {currentReview.warnings.map((w, idx) => (
              <WarningCard key={w.id} warning={w} index={idx} />
            ))}
          </div>
        </Card>
      )}

      {/* Recommendations */}
      {currentReview.recommendations.length > 0 && (
        <Card padding="md" className="space-y-3">
          <div className="flex items-center gap-2">
            <ShieldCheck size={15} className="text-[var(--color-info)]" />
            <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">
              Recommendations ({currentReview.recommendations.length})
            </h3>
          </div>
          <ol className="space-y-2">
            {currentReview.recommendations.map((r, idx) => (
              <motion.li
                key={idx}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.08 }}
                className="flex items-start gap-2.5"
              >
                <span className="h-5 w-5 shrink-0 flex items-center justify-center rounded-full bg-[var(--color-info)]/10 text-[10px] font-bold text-[var(--color-info)]">
                  {idx + 1}
                </span>
                <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed">{r}</p>
              </motion.li>
            ))}
          </ol>
        </Card>
      )}

      {/* Decision panel */}
      {currentReview.overallStatus === "pending" || currentReview.overallStatus === "needs_revision" ? (
        <Card padding="md" className="space-y-3">
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Validation Decision</h3>

          <button
            type="button"
            onClick={() => setShowNotes(!showNotes)}
            className="flex items-center gap-1.5 text-xs text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)] transition-colors"
          >
            <MessageSquare size={12} />
            {showNotes ? "Hide" : "Add"} review notes
            {showNotes ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
          </button>

          <AnimatePresence>
            {showNotes && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: "auto", opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
              >
                <textarea
                  value={reviewNotes}
                  onChange={(e) => setReviewNotes(e.target.value)}
                  placeholder="Add your validation review notes…"
                  rows={4}
                  className={cn(
                    "w-full rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)]",
                    "px-3 py-2 text-sm text-[var(--color-text-primary)]",
                    "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                  )}
                />
              </motion.div>
            )}
          </AnimatePresence>

          <div className="flex items-center gap-3">
            <Button variant="primary" size="md" onClick={handleApprove} isLoading={isSubmitting}>
              <CheckCircle2 size={14} /> Approve Validation
            </Button>
            <Button variant="danger" size="md" onClick={handleReject} isLoading={isSubmitting}>
              <XCircle size={14} /> Reject
            </Button>
          </div>
        </Card>
      ) : null}

      {/* Reviewer info */}
      {currentReview.reviewedBy && (
        <Card padding="sm" className="flex items-center gap-3">
          <div className="h-8 w-8 rounded-full bg-[var(--color-brand-500)]/10 flex items-center justify-center">
            <User2 size={14} className="text-[var(--color-brand-400)]" />
          </div>
          <div>
            <p className="text-xs font-semibold text-[var(--color-text-primary)]">{reviewer.name}</p>
            <p className="text-[10px] text-[var(--color-text-tertiary)]">{reviewer.role}</p>
          </div>
          <Badge variant="success" className="text-[9px] ml-auto">Reviewer</Badge>
        </Card>
      )}

      {/* Footer nav */}
      <div className="flex items-center justify-between pt-2">
        <Button variant="ghost" size="md" onClick={goPrevious}>← Back to Evidence</Button>
        {currentReview.overallStatus === "approved" && (
          <Button variant="primary" size="md" onClick={() => { markStepComplete("validation"); goNext(); }}>
            Generate Research Report →
          </Button>
        )}
      </div>
    </motion.div>
  );
}
