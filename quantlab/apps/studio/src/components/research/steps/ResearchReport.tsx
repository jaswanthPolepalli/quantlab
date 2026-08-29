"use client";

import { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  FileText, Download, Share2, TrendingUp, TrendingDown, Minus,
  ChevronDown, ChevronUp, BarChart2, Eye, Check, Loader2,
  BookOpen, AlertCircle, ArrowRight, Star,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Card, Badge } from "@/components/design-system";
import { MarkdownViewer } from "@/components/research/MarkdownViewer";
import { useResearchStore } from "@/lib/store/research";
import { researchReportService } from "@/lib/mock/services.research";
import { MOCK_RESEARCH_REPORTS } from "@/lib/mock/research";
import type { ResearchReport as ReportType, ReportMetric } from "@/types/research";

const TREND_CONFIG = {
  up: { icon: TrendingUp, color: "text-[var(--color-success)]" },
  down: { icon: TrendingDown, color: "text-[var(--color-error)]" },
  neutral: { icon: Minus, color: "text-[var(--color-text-tertiary)]" },
};

function MetricTile({ metric }: { metric: ReportMetric }) {
  const trendCfg = metric.trend ? TREND_CONFIG[metric.trend] : null;
  const TrendIcon = trendCfg?.icon;

  return (
    <Card padding="sm" className={cn(
      "space-y-1",
      metric.highlight && "border-[var(--color-brand-500)]/40 bg-[var(--color-brand-500)]/5"
    )}>
      <div className="flex items-center justify-between gap-1">
        <p className="text-[10px] text-[var(--color-text-tertiary)] leading-tight">{metric.label}</p>
        {TrendIcon && (
          <TrendIcon size={11} className={trendCfg!.color} />
        )}
        {metric.highlight && <Star size={10} className="text-[var(--color-brand-400)]" />}
      </div>
      <p className={cn(
        "text-lg font-bold tabular-nums leading-none",
        metric.highlight ? "text-[var(--color-brand-300)]" : "text-[var(--color-text-primary)]"
      )}>
        {typeof metric.value === "number" && metric.value < 1
          ? metric.value.toFixed(3)
          : metric.value}
        {metric.unit && <span className="text-xs font-normal text-[var(--color-text-tertiary)] ml-0.5">{metric.unit}</span>}
      </p>
    </Card>
  );
}

function SectionBlock({
  title,
  content,
  index,
}: {
  title: string;
  content: string;
  index: number;
}) {
  const [expanded, setExpanded] = useState(index === 0);

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.06 }}
    >
      <Card padding="none" className="overflow-hidden">
        <button
          type="button"
          onClick={() => setExpanded(!expanded)}
          className="w-full flex items-center justify-between gap-3 px-4 py-3 hover:bg-[var(--color-surface-2)] transition-colors text-left"
        >
          <span className="text-sm font-semibold text-[var(--color-text-primary)]">
            {index + 1}. {title}
          </span>
          {expanded ? (
            <ChevronUp size={14} className="text-[var(--color-text-tertiary)] shrink-0" />
          ) : (
            <ChevronDown size={14} className="text-[var(--color-text-tertiary)] shrink-0" />
          )}
        </button>
        <AnimatePresence>
          {expanded && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.25 }}
              className="overflow-hidden"
            >
              <div className="px-4 pb-4 border-t border-[var(--color-border-subtle)]">
                <MarkdownViewer content={content} className="pt-3" />
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </Card>
    </motion.div>
  );
}

type ViewMode = "structured" | "markdown";

export function ResearchReportView() {
  const { hypothesis, setReport, report, goPrevious } = useResearchStore();
  const [viewMode, setViewMode] = useState<ViewMode>("structured");
  const [isPublishing, setIsPublishing] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [published, setPublished] = useState(false);

  const { data: rpt, isLoading } = useQuery({
    queryKey: ["research-report", "EXP-2026-001"],
    queryFn: () => researchReportService.getForExperiment("EXP-2026-001"),
    initialData: MOCK_RESEARCH_REPORTS[0],
  });

  useEffect(() => {
    if (rpt) {
      setReport(rpt);
      setPublished(rpt.status === "published");
    }
  }, [rpt, setReport]);

  const currentReport = (report as ReportType | null) ?? rpt ?? MOCK_RESEARCH_REPORTS[0]!;

  const handlePublish = async () => {
    setIsPublishing(true);
    const updated = await researchReportService.publish(currentReport.id);
    if (updated) setReport(updated);
    setPublished(true);
    setIsPublishing(false);
  };

  const handleExport = async () => {
    setIsExporting(true);
    const md = await researchReportService.exportMarkdown(currentReport.id);
    // Simulate download
    const blob = new Blob([md], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${currentReport.id}-research-report.md`;
    a.click();
    URL.revokeObjectURL(url);
    setIsExporting(false);
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="animate-spin text-[var(--color-brand-400)]" size={32} />
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="space-y-5 max-w-4xl"
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-4 flex-wrap">
        <div className="min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <h2 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
              <FileText size={20} className="text-[var(--color-brand-400)]" />
              Research Report
            </h2>
            <Badge
              variant={published ? "success" : "default"}
              className="text-[10px]"
            >
              {published ? <><Check size={10} /> Published</> : "Draft"}
            </Badge>
          </div>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1 max-w-xl">{currentReport.title}</p>
        </div>

        <div className="flex items-center gap-2 flex-wrap shrink-0">
          {/* View mode toggle */}
          <div className="flex rounded-[var(--radius-md)] border border-[var(--color-border)] overflow-hidden">
            <button
              onClick={() => setViewMode("structured")}
              className={cn(
                "px-3 py-1.5 text-xs font-medium transition-colors",
                viewMode === "structured"
                  ? "bg-[var(--color-brand-500)]/10 text-[var(--color-brand-300)]"
                  : "text-[var(--color-text-secondary)] hover:bg-[var(--color-surface-2)]"
              )}
            >
              <BarChart2 size={12} className="inline mr-1" />
              Structured
            </button>
            <button
              onClick={() => setViewMode("markdown")}
              className={cn(
                "px-3 py-1.5 text-xs font-medium transition-colors border-l border-[var(--color-border)]",
                viewMode === "markdown"
                  ? "bg-[var(--color-brand-500)]/10 text-[var(--color-brand-300)]"
                  : "text-[var(--color-text-secondary)] hover:bg-[var(--color-surface-2)]"
              )}
            >
              <Eye size={12} className="inline mr-1" />
              Preview
            </button>
          </div>

          <Button variant="secondary" size="sm" onClick={handleExport} isLoading={isExporting}>
            <Download size={13} />
            Export
          </Button>
          {!published && (
            <Button variant="primary" size="sm" onClick={handlePublish} isLoading={isPublishing}>
              <Share2 size={13} />
              Publish
            </Button>
          )}
        </div>
      </div>

      <AnimatePresence mode="wait">
        {viewMode === "structured" ? (
          <motion.div
            key="structured"
            initial={{ opacity: 0, x: 10 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -10 }}
            transition={{ duration: 0.2 }}
            className="space-y-5"
          >
            {/* Executive Summary */}
            <Card padding="md" className="space-y-3">
              <div className="flex items-center gap-2">
                <BookOpen size={15} className="text-[var(--color-brand-400)]" />
                <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Executive Summary</h3>
              </div>
              <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">
                {currentReport.executiveSummary}
              </p>
            </Card>

            {/* Key Metrics */}
            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Key Metrics</h3>
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
                {currentReport.metrics.map((metric, idx) => (
                  <motion.div
                    key={metric.label}
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: idx * 0.06 }}
                  >
                    <MetricTile metric={metric} />
                  </motion.div>
                ))}
              </div>
            </div>

            {/* Evidence & Validation Links */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Card padding="md" className="space-y-2">
                <div className="flex items-center gap-2">
                  <FileText size={14} className="text-[var(--color-brand-400)]" />
                  <h3 className="text-xs font-semibold text-[var(--color-text-primary)]">
                    Evidence ({currentReport.evidenceIds.length})
                  </h3>
                </div>
                {currentReport.evidenceIds.map((id) => (
                  <div key={id} className="flex items-center gap-2">
                    <Check size={11} className="text-[var(--color-success)] shrink-0" />
                    <span className="text-[11px] font-mono text-[var(--color-brand-300)]">{id}</span>
                  </div>
                ))}
              </Card>
              <Card padding="md" className="space-y-2">
                <div className="flex items-center gap-2">
                  <BarChart2 size={14} className="text-[var(--color-success)]" />
                  <h3 className="text-xs font-semibold text-[var(--color-text-primary)]">
                    Validation ({currentReport.validationIds.length})
                  </h3>
                </div>
                {currentReport.validationIds.map((id) => (
                  <div key={id} className="flex items-center gap-2">
                    <Check size={11} className="text-[var(--color-success)] shrink-0" />
                    <span className="text-[11px] font-mono text-[var(--color-brand-300)]">{id}</span>
                  </div>
                ))}
              </Card>
            </div>

            {/* Report Sections */}
            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Report Sections</h3>
              {[...currentReport.sections].sort((a, b) => a.order - b.order).map((section, idx) => (
                <SectionBlock
                  key={section.id}
                  title={section.title}
                  content={section.content}
                  index={idx}
                />
              ))}
            </div>

            {/* Conclusions, Limitations, Next Steps */}
            <div className="grid grid-cols-1 gap-4">
              <Card padding="md" className="space-y-2 border-[var(--color-success)]/30 bg-[var(--color-success)]/5">
                <div className="flex items-center gap-2">
                  <Check size={14} className="text-[var(--color-success)]" />
                  <h3 className="text-sm font-semibold text-[var(--color-success)]">Conclusions</h3>
                </div>
                <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed">{currentReport.conclusions}</p>
              </Card>

              <Card padding="md" className="space-y-2 border-[var(--color-warning)]/30 bg-[var(--color-warning)]/5">
                <div className="flex items-center gap-2">
                  <AlertCircle size={14} className="text-[var(--color-warning)]" />
                  <h3 className="text-sm font-semibold text-[var(--color-warning)]">Limitations</h3>
                </div>
                <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed">{currentReport.limitations}</p>
              </Card>

              <Card padding="md" className="space-y-2 border-[var(--color-info)]/30 bg-[var(--color-info)]/5">
                <div className="flex items-center gap-2">
                  <ArrowRight size={14} className="text-[var(--color-info)]" />
                  <h3 className="text-sm font-semibold text-[var(--color-info)]">Next Steps</h3>
                </div>
                <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed whitespace-pre-line">{currentReport.nextSteps}</p>
              </Card>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="markdown"
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 10 }}
            transition={{ duration: 0.2 }}
          >
            <Card padding="lg">
              <MarkdownViewer content={currentReport.markdownContent} />
            </Card>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Publish confirmation */}
      {published && (
        <motion.div
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          className="flex items-center gap-3 p-4 rounded-[var(--radius-lg)] bg-[var(--color-success)]/10 border border-[var(--color-success)]/30"
        >
          <Check size={20} className="text-[var(--color-success)] shrink-0" />
          <div>
            <p className="text-sm font-semibold text-[var(--color-success)]">Report Published Successfully</p>
            <p className="text-xs text-[var(--color-text-secondary)] mt-0.5">
              {currentReport.title} is now available in the Reports library.
            </p>
          </div>
        </motion.div>
      )}

      {/* Footer nav */}
      <div className="flex items-center justify-between pt-2">
        <Button variant="ghost" size="md" onClick={goPrevious}>← Back to Validation</Button>
        {published && (
          <Badge variant="success" className="text-xs">
            <Check size={11} /> Journey Complete
          </Badge>
        )}
      </div>
    </motion.div>
  );
}
