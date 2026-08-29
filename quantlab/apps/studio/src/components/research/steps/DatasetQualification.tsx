"use client";

import { useState, useEffect } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  CheckCircle2, AlertTriangle, XCircle, ThumbsUp, ThumbsDown,
  RefreshCw, Database, Shield, Zap, Clock, BarChart2, ChevronDown, ChevronUp,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Card, Badge } from "@/components/design-system";
import { ProgressRing } from "@/components/design-system";
import { useResearchStore } from "@/lib/store/research";
import { qualificationService } from "@/lib/mock/services.research";
import { MOCK_QUALIFICATIONS } from "@/lib/mock/research";
import type { QualificationCheck, CheckSeverity } from "@/types/research";

const STATUS_CONFIG = {
  qualified: { label: "Qualified", color: "var(--color-success)", badge: "success" as const, icon: CheckCircle2 },
  qualified_with_warnings: { label: "Qualified with Warnings", color: "var(--color-warning)", badge: "warning" as const, icon: AlertTriangle },
  disqualified: { label: "Disqualified", color: "var(--color-error)", badge: "error" as const, icon: XCircle },
};

const CHECK_SEVERITY_CONFIG: Record<CheckSeverity, { icon: typeof CheckCircle2; color: string; bg: string }> = {
  pass: { icon: CheckCircle2, color: "text-[var(--color-success)]", bg: "bg-[var(--color-success)]/8" },
  warning: { icon: AlertTriangle, color: "text-[var(--color-warning)]", bg: "bg-[var(--color-warning)]/8" },
  failure: { icon: XCircle, color: "text-[var(--color-error)]", bg: "bg-[var(--color-error)]/8" },
};

const CATEGORY_ICONS: Record<string, typeof Database> = {
  completeness: Database,
  quality: Shield,
  coverage: BarChart2,
  consistency: Zap,
  timeliness: Clock,
};

function QualificationCheckRow({ check, index }: { check: QualificationCheck; index: number }) {
  const [expanded, setExpanded] = useState(false);
  const config = CHECK_SEVERITY_CONFIG[check.status];
  const Icon = config.icon;
  const CatIcon = CATEGORY_ICONS[check.category] ?? Database;

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05 }}
      className={cn("rounded-[var(--radius-md)] border overflow-hidden transition-all duration-200", config.bg,
        check.status === "pass" ? "border-[var(--color-success)]/20" :
        check.status === "warning" ? "border-[var(--color-warning)]/30" :
        "border-[var(--color-error)]/30"
      )}
    >
      <button
        type="button"
        onClick={() => check.details && setExpanded(!expanded)}
        className="w-full text-left p-3 flex items-start gap-3"
      >
        <Icon size={15} className={cn("shrink-0 mt-0.5", config.color)} />
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-xs font-semibold text-[var(--color-text-primary)]">{check.name}</span>
            <div className="flex items-center gap-1">
              <CatIcon size={11} className="text-[var(--color-text-disabled)]" />
              <span className="text-[10px] text-[var(--color-text-disabled)] capitalize">{check.category}</span>
            </div>
          </div>
          <p className="text-xs text-[var(--color-text-secondary)] mt-0.5 leading-snug">{check.message}</p>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <span className={cn("text-sm font-bold tabular-nums", config.color)}>{check.score}</span>
          {check.details && (
            expanded ? <ChevronUp size={12} className="text-[var(--color-text-tertiary)]" /> :
                       <ChevronDown size={12} className="text-[var(--color-text-tertiary)]" />
          )}
        </div>
      </button>
      <AnimatePresence>
        {expanded && check.details && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden"
          >
            <div className="px-3 pb-3 pt-0 pl-10 border-t border-[var(--color-border-subtle)]">
              <p className="text-[11px] text-[var(--color-text-secondary)] leading-relaxed mt-2">
                {check.details}
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}

export function DatasetQualificationReview() {
  const { experimentConfig, qualification, setQualification, markStepComplete, goNext, goPrevious } = useResearchStore();
  const [isRunning, setIsRunning] = useState(false);
  const [rejectReason, setRejectReason] = useState("");
  const [showRejectInput, setShowRejectInput] = useState(false);

  // Load qualification for current config
  const { data: qual, isLoading, refetch } = useQuery({
    queryKey: ["qualification", experimentConfig?.id],
    queryFn: async () => {
      const existing = await qualificationService.getForConfig(experimentConfig?.id ?? "cfg-001");
      if (existing) return existing;
      // Fall back to mock
      return MOCK_QUALIFICATIONS[0]!;
    },
    enabled: true,
  });

  useEffect(() => {
    if (qual) setQualification(qual);
  }, [qual, setQualification]);

  const currentQual = qualification ?? qual ?? MOCK_QUALIFICATIONS[0]!;

  const handleRerun = async () => {
    setIsRunning(true);
    const result = await qualificationService.runQualification(experimentConfig?.id ?? "cfg-001");
    setQualification(result);
    setIsRunning(false);
  };

  const handleApprove = async () => {
    const updated = await qualificationService.approve(currentQual.id, "res-001");
    if (updated) setQualification(updated);
    markStepComplete("qualification");
    goNext();
  };

  const handleReject = async () => {
    if (!rejectReason.trim()) return;
    const updated = await qualificationService.reject(currentQual.id, "res-001", rejectReason);
    if (updated) setQualification(updated);
    setShowRejectInput(false);
    setRejectReason("");
  };

  const statusCfg = STATUS_CONFIG[currentQual.status];
  const StatusIcon = statusCfg.icon;
  const passCount = currentQual.checks.filter((c) => c.status === "pass").length;
  const warnCount = currentQual.checks.filter((c) => c.status === "warning").length;
  const failCount = currentQual.checks.filter((c) => c.status === "failure").length;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="space-y-5 max-w-3xl"
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
            <Database size={20} className="text-[var(--color-brand-400)]" />
            Dataset Qualification Review
          </h2>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
            Review dataset quality checks, warnings, and recommendations before launching the experiment.
          </p>
        </div>
        <Button variant="secondary" size="sm" onClick={handleRerun} isLoading={isRunning}>
          <RefreshCw size={13} />
          Re-run
        </Button>
      </div>

      {/* Overall Score Card */}
      <Card padding="lg">
        <div className="flex items-center gap-6">
          <ProgressRing
            value={currentQual.overallScore / 100}
            size={88}
            strokeWidth={7}
            color={statusCfg.color}
            label={`${currentQual.overallScore}`}
          />
          <div className="flex-1">
            <div className="flex items-center gap-3 flex-wrap">
              <StatusIcon size={18} style={{ color: statusCfg.color }} />
              <h3 className="text-lg font-bold text-[var(--color-text-primary)]">
                {statusCfg.label}
              </h3>
              <Badge variant={statusCfg.badge}>{currentQual.overallScore}/100</Badge>
            </div>
            <p className="text-sm text-[var(--color-text-secondary)] mt-1">
              Qualification run on {new Date(currentQual.qualifiedAt).toLocaleDateString()}
            </p>
            <div className="flex gap-4 mt-3">
              <div className="flex items-center gap-1.5">
                <CheckCircle2 size={13} className="text-[var(--color-success)]" />
                <span className="text-xs font-semibold text-[var(--color-success)]">{passCount} passed</span>
              </div>
              <div className="flex items-center gap-1.5">
                <AlertTriangle size={13} className="text-[var(--color-warning)]" />
                <span className="text-xs font-semibold text-[var(--color-warning)]">{warnCount} warnings</span>
              </div>
              {failCount > 0 && (
                <div className="flex items-center gap-1.5">
                  <XCircle size={13} className="text-[var(--color-error)]" />
                  <span className="text-xs font-semibold text-[var(--color-error)]">{failCount} failures</span>
                </div>
              )}
            </div>
          </div>
          {currentQual.approved && (
            <Badge variant="success" className="text-xs shrink-0">
              <CheckCircle2 size={11} /> Approved
            </Badge>
          )}
        </div>
      </Card>

      {/* Qualification Checks */}
      <Card padding="md" className="space-y-3">
        <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Qualification Checks</h3>
        <div className="space-y-2">
          {currentQual.checks.map((check, idx) => (
            <QualificationCheckRow key={check.id} check={check} index={idx} />
          ))}
        </div>
      </Card>

      {/* Warnings */}
      {currentQual.warnings.length > 0 && (
        <Card padding="md" className="space-y-3 border-[var(--color-warning)]/30 bg-[var(--color-warning)]/5">
          <div className="flex items-center gap-2">
            <AlertTriangle size={15} className="text-[var(--color-warning)]" />
            <h3 className="text-sm font-semibold text-[var(--color-warning)]">Warnings ({currentQual.warnings.length})</h3>
          </div>
          <ul className="space-y-2">
            {currentQual.warnings.map((w, i) => (
              <motion.li
                key={i}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.08 }}
                className="flex items-start gap-2 text-xs text-[var(--color-text-secondary)]"
              >
                <span className="text-[var(--color-warning)] mt-0.5 shrink-0">•</span>
                {w}
              </motion.li>
            ))}
          </ul>
        </Card>
      )}

      {/* Recommendations */}
      {currentQual.recommendations.length > 0 && (
        <Card padding="md" className="space-y-3">
          <div className="flex items-center gap-2">
            <Shield size={15} className="text-[var(--color-info)]" />
            <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Recommendations</h3>
          </div>
          <ul className="space-y-2">
            {currentQual.recommendations.map((r, i) => (
              <motion.li
                key={i}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.08 }}
                className="flex items-start gap-2 text-xs text-[var(--color-text-secondary)]"
              >
                <span className="text-[var(--color-info)] font-bold mt-0.5 shrink-0">{i + 1}.</span>
                {r}
              </motion.li>
            ))}
          </ul>
        </Card>
      )}

      {/* Approval Decision */}
      {!currentQual.approved && (
        <Card padding="md" className="space-y-3">
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Qualification Decision</h3>
          <p className="text-xs text-[var(--color-text-tertiary)]">
            Review the qualification results above, then approve or reject the dataset for this experiment.
          </p>
          <div className="flex items-center gap-3">
            <Button variant="primary" size="md" onClick={handleApprove}
              disabled={currentQual.status === "disqualified"}
            >
              <ThumbsUp size={14} /> Approve & Launch
            </Button>
            <Button
              variant="danger"
              size="md"
              onClick={() => setShowRejectInput(!showRejectInput)}
            >
              <ThumbsDown size={14} /> Reject
            </Button>
          </div>
          <AnimatePresence>
            {showRejectInput && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: "auto", opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                className="overflow-hidden space-y-2"
              >
                <textarea
                  value={rejectReason}
                  onChange={(e) => setRejectReason(e.target.value)}
                  placeholder="Provide a reason for rejection..."
                  rows={3}
                  className={cn(
                    "w-full rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)]",
                    "px-3 py-2 text-sm text-[var(--color-text-primary)]",
                    "focus:outline-none focus:ring-1 focus:ring-[var(--color-error)]"
                  )}
                />
                <Button variant="danger" size="sm" onClick={handleReject} disabled={!rejectReason.trim()}>
                  Confirm Rejection
                </Button>
              </motion.div>
            )}
          </AnimatePresence>
        </Card>
      )}

      {/* Footer nav */}
      <div className="flex items-center justify-between pt-2">
        <Button variant="ghost" size="md" onClick={goPrevious}>← Back to Experiment Builder</Button>
        {currentQual.approved && (
          <Button variant="primary" size="md" onClick={() => { markStepComplete("qualification"); goNext(); }}>
            Continue to Execution →
          </Button>
        )}
      </div>
    </motion.div>
  );
}
