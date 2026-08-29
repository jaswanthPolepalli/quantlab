"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  X, ExternalLink, Hash, Database, FlaskConical, Tag,
  Clock, Shield, FileText, GitBranch, CheckCircle, AlertTriangle,
  Users, Copy, Check
} from "lucide-react";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { Avatar } from "@/components/design-system/Avatar";
import { Button } from "@/components/design-system/Button";
import { ConfidenceIndicator } from "./ConfidenceIndicator";
import { ConfidenceTrendChart } from "./ConfidenceChart";
import { VersionHistory } from "./VersionHistory";
import { formatDate, formatDateTime, cn } from "@/lib/utils";
import type { RichEvidence } from "@/types/evidence";

const TYPE_VARIANT: Record<string, string> = {
  quantitative: "brand",
  qualitative: "default",
  statistical: "info",
  computational: "success",
  observational: "warning",
};

interface EvidenceMetadataPanelProps {
  evidence: RichEvidence;
  onClose?: () => void;
  onCompare?: (id: string) => void;
  mode?: "drawer" | "page";
  className?: string;
}

type Tab = "overview" | "metrics" | "validation" | "history" | "related";

export function EvidenceMetadataPanel({
  evidence: ev,
  onClose,
  onCompare,
  mode = "drawer",
  className,
}: EvidenceMetadataPanelProps) {
  const [activeTab, setActiveTab] = useState<Tab>("overview");
  const [copied, setCopied] = useState(false);

  function copyId() {
    navigator.clipboard.writeText(ev.id);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  const panelClass = cn(
    "flex flex-col bg-[var(--color-surface-1)] overflow-hidden",
    mode === "drawer" && "h-full",
    className
  );

  return (
    <div className={panelClass} role="dialog" aria-label={`Evidence detail: ${ev.title}`} aria-modal={mode === "drawer"}>
      {/* Header */}
      <div className="flex items-start justify-between gap-3 p-5 border-b border-[var(--color-border)]">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 mb-2 flex-wrap">
            <button
              onClick={copyId}
              className="flex items-center gap-1 text-[10px] font-mono text-[var(--color-text-disabled)] hover:text-[var(--color-brand-400)] transition-colors"
              title="Copy ID"
            >
              <Hash size={10} />
              {ev.id}
              {copied ? <Check size={10} className="text-[var(--color-success)]" /> : <Copy size={10} />}
            </button>
            <Badge variant={(TYPE_VARIANT[ev.type] ?? "default") as any}>{ev.type}</Badge>
            <StatusBadge status={ev.validationStatus} />
            <span className="text-[10px] text-[var(--color-text-disabled)]">v{ev.version}</span>
          </div>
          <h2 className="text-base font-bold text-[var(--color-text-primary)] leading-snug">
            {ev.title}
          </h2>
        </div>
        <div className="flex items-center gap-1 shrink-0">
          {onCompare && (
            <Button variant="secondary" size="sm" onClick={() => onCompare(ev.id)}>
              <ExternalLink size={13} />
              Compare
            </Button>
          )}
          {onClose && (
            <Button variant="ghost" size="icon" onClick={onClose} aria-label="Close panel">
              <X size={16} />
            </Button>
          )}
        </div>
      </div>

      {/* Confidence + key meta strip */}
      <div className="flex items-center gap-4 px-5 py-3 bg-[var(--color-surface-0)]/50 border-b border-[var(--color-border-subtle)]">
        <ConfidenceIndicator value={ev.confidence} size="md" showLabel />
        <div className="flex-1 grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
          <MetaItem icon={<FlaskConical size={11} />} label="Experiment" value={ev.experimentId} />
          <MetaItem icon={<Database size={11} />} label="Dataset" value={ev.datasetInfo.name} />
          <MetaItem icon={<FileText size={11} />} label="Program" value={ev.researchProgram.split("-").slice(0, 2).join("-")} />
          <MetaItem icon={<GitBranch size={11} />} label="Hypothesis" value={ev.hypothesisId} />
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-[var(--color-border)] bg-[var(--color-surface-0)]/30">
        {(["overview", "metrics", "validation", "history", "related"] as Tab[]).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            role="tab"
            aria-selected={activeTab === tab}
            aria-controls={`tab-panel-${tab}`}
            className={cn(
              "flex-1 px-2 py-2.5 text-xs font-medium capitalize transition-colors relative",
              activeTab === tab
                ? "text-[var(--color-brand-400)]"
                : "text-[var(--color-text-tertiary)] hover:text-[var(--color-text-secondary)]"
            )}
          >
            {tab}
            {activeTab === tab && (
              <motion.div
                layoutId="tab-indicator"
                className="absolute bottom-0 left-0 right-0 h-0.5 bg-[var(--color-brand-400)]"
              />
            )}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-y-auto">
        <AnimatePresence mode="wait">
          {activeTab === "overview" && (
            <motion.div
              key="overview"
              id="tab-panel-overview"
              role="tabpanel"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="p-5 space-y-5"
            >
              <Section title="Summary">
                <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">{ev.summary}</p>
              </Section>
              <Section title="Methodology">
                <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed">{ev.methodology}</p>
              </Section>
              <Section title="Findings">
                <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed">{ev.findings}</p>
              </Section>
              <Section title="Limitations">
                <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed text-[var(--color-warning)]">
                  ⚠ {ev.limitations}
                </p>
              </Section>
              <Section title="Confidence History">
                <ConfidenceTrendChart data={ev.confidenceHistory} height={160} />
                <div className="flex gap-3 mt-2 text-[10px] text-[var(--color-text-disabled)]">
                  <span className="flex items-center gap-1"><span className="h-px w-4 bg-[var(--color-success)] inline-block" />≥80% threshold</span>
                  <span className="flex items-center gap-1"><span className="h-px w-4 bg-[var(--color-warning)] inline-block" />≥60% threshold</span>
                </div>
              </Section>
              <Section title="Tags">
                <div className="flex flex-wrap gap-1.5">
                  {ev.tags.map((tag) => (
                    <Badge key={tag} variant="outline" className="text-[10px]">
                      <Tag size={9} />{tag}
                    </Badge>
                  ))}
                </div>
              </Section>
              <Section title="Checksum">
                <code className="text-[10px] font-mono text-[var(--color-text-disabled)] bg-[var(--color-surface-2)] px-2 py-1 rounded break-all">
                  {ev.checksum}
                </code>
              </Section>
              <Section title="Researchers">
                <div className="space-y-2">
                  <div className="flex items-center gap-2">
                    <Avatar name={ev.researcher.name} size="sm" />
                    <div>
                      <div className="text-xs font-medium text-[var(--color-text-primary)]">{ev.researcher.name}</div>
                      <div className="text-[10px] text-[var(--color-text-disabled)]">{ev.researcher.role} · Lead</div>
                    </div>
                  </div>
                  {ev.reviewers.map((r) => (
                    <div key={r.id} className="flex items-center gap-2">
                      <Avatar name={r.name} size="sm" />
                      <div>
                        <div className="text-xs font-medium text-[var(--color-text-primary)]">{r.name}</div>
                        <div className="text-[10px] text-[var(--color-text-disabled)]">{r.role} · Reviewer</div>
                      </div>
                    </div>
                  ))}
                </div>
              </Section>
              <Section title="Timestamps">
                <div className="space-y-1 text-xs">
                  <TimestampRow label="Created" value={formatDateTime(ev.createdAt)} />
                  <TimestampRow label="Updated" value={formatDateTime(ev.updatedAt)} />
                  {ev.publishedAt && <TimestampRow label="Published" value={formatDateTime(ev.publishedAt)} />}
                </div>
              </Section>
            </motion.div>
          )}

          {activeTab === "metrics" && (
            <motion.div
              key="metrics"
              id="tab-panel-metrics"
              role="tabpanel"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="p-5 space-y-5"
            >
              <Section title="Performance Metrics">
                <div className="grid grid-cols-2 gap-3">
                  {Object.entries(ev.metrics).map(([k, v]) => {
                    if (v === undefined) return null;
                    return (
                      <MetricRow
                        key={k}
                        label={k.replace(/([A-Z])/g, " $1").trim()}
                        value={formatMetric(k, v)}
                        positive={isPositiveMetric(k, v)}
                      />
                    );
                  })}
                </div>
              </Section>
              <Section title="Dataset">
                <div className="rounded-lg border border-[var(--color-border-subtle)] p-3 space-y-1.5 text-xs">
                  <div className="font-medium text-[var(--color-text-primary)]">{ev.datasetInfo.name}</div>
                  <div className="text-[var(--color-text-disabled)]">{ev.datasetInfo.source}</div>
                  <div className="text-[var(--color-text-disabled)]">
                    {ev.datasetInfo.startDate} → {ev.datasetInfo.endDate}
                  </div>
                  <div className="text-[var(--color-text-disabled)]">
                    {(ev.datasetInfo.rowCount / 1e6).toFixed(1)}M rows
                  </div>
                </div>
              </Section>
              <Section title="Experiment">
                <div className="rounded-lg border border-[var(--color-border-subtle)] p-3 space-y-1.5 text-xs">
                  <div className="font-medium text-[var(--color-text-primary)]">{ev.experimentInfo.title}</div>
                  <div className="text-[var(--color-text-disabled)]">Strategy: {ev.experimentInfo.strategy}</div>
                  <div className="text-[var(--color-text-disabled)]">Universe: {ev.experimentInfo.universe}</div>
                  <StatusBadge status={ev.experimentInfo.status} />
                </div>
              </Section>
            </motion.div>
          )}

          {activeTab === "validation" && (
            <motion.div
              key="validation"
              id="tab-panel-validation"
              role="tabpanel"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="p-5 space-y-4"
            >
              {ev.validation ? (
                <>
                  <div className="flex items-center justify-between">
                    <StatusBadge status={ev.validation.status} />
                    {ev.validation.score !== undefined && (
                      <span className="text-2xl font-bold tabular-nums text-[var(--color-text-primary)]">
                        {ev.validation.score}
                        <span className="text-sm text-[var(--color-text-disabled)] font-normal">/100</span>
                      </span>
                    )}
                  </div>
                  <Section title="Reviewer">
                    <div className="flex items-center gap-2">
                      <Avatar name={ev.validation.reviewer.name} size="sm" />
                      <div>
                        <div className="text-xs font-medium text-[var(--color-text-primary)]">{ev.validation.reviewer.name}</div>
                        <div className="text-[10px] text-[var(--color-text-disabled)]">{ev.validation.reviewer.role}</div>
                      </div>
                    </div>
                  </Section>
                  {ev.validation.findings.length > 0 && (
                    <Section title="Findings">
                      <ul className="space-y-1.5">
                        {ev.validation.findings.map((f, i) => (
                          <li key={i} className="flex items-start gap-2 text-xs text-[var(--color-text-secondary)]">
                            <CheckCircle size={11} className="text-[var(--color-success)] mt-0.5 shrink-0" />
                            {f}
                          </li>
                        ))}
                      </ul>
                    </Section>
                  )}
                  {ev.validation.recommendations.length > 0 && (
                    <Section title="Recommendations">
                      <ul className="space-y-1.5">
                        {ev.validation.recommendations.map((r, i) => (
                          <li key={i} className="flex items-start gap-2 text-xs text-[var(--color-warning)]">
                            <AlertTriangle size={11} className="mt-0.5 shrink-0" />
                            {r}
                          </li>
                        ))}
                      </ul>
                    </Section>
                  )}
                  {ev.validation.completedAt && (
                    <Section title="Completed">
                      <span className="text-xs text-[var(--color-text-disabled)]">
                        {formatDateTime(ev.validation.completedAt)}
                      </span>
                    </Section>
                  )}
                </>
              ) : (
                <div className="py-12 text-center text-xs text-[var(--color-text-disabled)]">
                  No validation assigned
                </div>
              )}
            </motion.div>
          )}

          {activeTab === "history" && (
            <motion.div
              key="history"
              id="tab-panel-history"
              role="tabpanel"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="p-5"
            >
              <VersionHistory versions={ev.versions} />
            </motion.div>
          )}

          {activeTab === "related" && (
            <motion.div
              key="related"
              id="tab-panel-related"
              role="tabpanel"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="p-5"
            >
              {ev.relatedIds.length === 0 ? (
                <div className="py-12 text-center text-xs text-[var(--color-text-disabled)]">
                  No related evidence linked
                </div>
              ) : (
                <div className="space-y-2">
                  {ev.relatedIds.map((id) => (
                    <div
                      key={id}
                      className="flex items-center gap-3 p-3 rounded-lg border border-[var(--color-border-subtle)] bg-[var(--color-surface-2)] text-xs"
                    >
                      <ExternalLink size={12} className="text-[var(--color-brand-400)] shrink-0" />
                      <span className="font-mono text-[var(--color-text-primary)]">{id}</span>
                    </div>
                  ))}
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}

// ── Helpers ───────────────────────────────────────────────────────────────────

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="space-y-2">
      <h3 className="text-[10px] uppercase tracking-wider font-semibold text-[var(--color-text-disabled)]">
        {title}
      </h3>
      {children}
    </div>
  );
}

function MetaItem({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="flex items-center gap-1.5 min-w-0">
      <span className="text-[var(--color-text-disabled)] shrink-0">{icon}</span>
      <span className="text-[var(--color-text-disabled)] shrink-0">{label}:</span>
      <span className="font-mono text-[var(--color-text-primary)] truncate">{value}</span>
    </div>
  );
}

function TimestampRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center gap-2">
      <Clock size={10} className="text-[var(--color-text-disabled)]" />
      <span className="text-[var(--color-text-disabled)] w-16 shrink-0">{label}:</span>
      <span className="text-[var(--color-text-secondary)] font-mono">{value}</span>
    </div>
  );
}

function MetricRow({ label, value, positive }: { label: string; value: string; positive?: boolean }) {
  const color = positive === true ? "text-[var(--color-success)]" : positive === false ? "text-[var(--color-error)]" : "text-[var(--color-text-primary)]";
  return (
    <div className="flex items-center justify-between p-2 rounded bg-[var(--color-surface-2)] border border-[var(--color-border-subtle)]">
      <span className="text-[10px] text-[var(--color-text-disabled)] capitalize">{label}</span>
      <span className={cn("text-xs font-semibold tabular-nums font-mono", color)}>{value}</span>
    </div>
  );
}

function formatMetric(key: string, value: number): string {
  switch (key) {
    case "returns":
    case "maxDrawdown":
    case "alpha":
    case "winRate":
      return `${(value * 100).toFixed(1)}%`;
    case "pValue":
      return value < 0.001 ? "<0.001" : value.toFixed(3);
    case "sampleSize":
      return value.toLocaleString();
    default:
      return value.toFixed(2);
  }
}

function isPositiveMetric(key: string, value: number): boolean | undefined {
  if (["returns", "alpha", "winRate", "sharpe", "informationRatio", "calmarRatio", "sortinoRatio"].includes(key)) return value > 0;
  if (["maxDrawdown"].includes(key)) return value > -0.05;
  return undefined;
}
