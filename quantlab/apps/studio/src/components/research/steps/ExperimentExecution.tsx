"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Play, Terminal, ChevronDown, ChevronUp, Cpu, CheckCircle2,
  AlertTriangle, Info, Zap, Clock, BarChart2,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Card, Badge } from "@/components/design-system";
import { ProgressRing } from "@/components/design-system";
import { ProgressTimeline } from "@/components/research/ProgressTimeline";
import { useResearchStore } from "@/lib/store/research";
import { executionService } from "@/lib/mock/services.research";
import { MOCK_EXECUTIONS } from "@/lib/mock/research";
import type { ExperimentExecution as ExecutionType, LogEntry } from "@/types/research";

const LOG_LEVEL_CONFIG = {
  info: { color: "text-[var(--color-text-secondary)]", prefix: "INFO ", dot: "bg-[var(--color-info)]" },
  warn: { color: "text-[var(--color-warning)]", prefix: "WARN ", dot: "bg-[var(--color-warning)]" },
  error: { color: "text-[var(--color-error)]", prefix: "ERR  ", dot: "bg-[var(--color-error)]" },
  debug: { color: "text-[var(--color-text-disabled)]", prefix: "DBG  ", dot: "bg-[var(--color-text-disabled)]" },
  success: { color: "text-[var(--color-success)]", prefix: "OK   ", dot: "bg-[var(--color-success)]" },
};

function LogLine({ entry, index }: { entry: LogEntry; index: number }) {
  const cfg = LOG_LEVEL_CONFIG[entry.level];
  const ts = new Date(entry.timestamp).toISOString().substring(11, 23);

  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: Math.min(index * 0.02, 0.3) }}
      className="flex items-start gap-2 py-0.5 font-mono text-[11px] leading-relaxed"
    >
      <span className="text-[var(--color-text-disabled)] tabular-nums shrink-0">{ts}</span>
      <span className={cn("shrink-0 font-bold", cfg.color)}>{cfg.prefix}</span>
      <span className="text-[var(--color-text-tertiary)] shrink-0">[{entry.source}]</span>
      <span className={cn(cfg.color, "break-all")}>{entry.message}</span>
    </motion.div>
  );
}

export function ExperimentExecutionView() {
  const { experimentConfig, setExecution, appendLog, execution, markStepComplete, goNext, goPrevious } = useResearchStore();
  const [isLaunching, setIsLaunching] = useState(false);
  const [hasStarted, setHasStarted] = useState(false);
  const [showLogs, setShowLogs] = useState(true);
  const [localExecution, setLocalExecution] = useState<ExecutionType | null>(
    execution ?? MOCK_EXECUTIONS[0] ?? null
  );
  const logsRef = useRef<HTMLDivElement>(null);

  // Auto-scroll logs
  useEffect(() => {
    if (logsRef.current && showLogs) {
      logsRef.current.scrollTop = logsRef.current.scrollHeight;
    }
  }, [localExecution?.logs.length, showLogs]);

  const handleLaunch = useCallback(async () => {
    setIsLaunching(true);
    setHasStarted(true);
    setShowLogs(true);

    const configId = experimentConfig?.id ?? "cfg-001";

    await executionService.runLive(
      configId,
      (updated) => {
        setLocalExecution({ ...updated });
        setExecution({ ...updated });
      },
      (entry) => {
        appendLog(entry);
      }
    );

    setIsLaunching(false);
  }, [experimentConfig?.id, setExecution, appendLog]);

  // Load existing completed execution for demo
  useEffect(() => {
    if (!execution && !hasStarted) {
      setLocalExecution(MOCK_EXECUTIONS[0] ?? null);
    }
  }, [execution, hasStarted]);

  const exec = localExecution;
  const isComplete = exec?.status === "completed";
  const isFailed = exec?.status === "failed";
  const isRunning = exec && exec.status !== "completed" && exec.status !== "failed";

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="space-y-5 max-w-4xl"
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
            <Cpu size={20} className="text-[var(--color-brand-400)]" />
            Experiment Execution
          </h2>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
            Monitor live execution progress, lifecycle events, and streaming logs.
          </p>
        </div>
        {!hasStarted && (
          <Button
            variant="primary"
            size="md"
            onClick={handleLaunch}
            isLoading={isLaunching}
            className="shrink-0"
          >
            <Play size={14} />
            Launch Experiment
          </Button>
        )}
      </div>

      {exec && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Left: Progress + Lifecycle */}
          <div className="space-y-4">
            {/* Overall progress */}
            <Card padding="md" className="flex flex-col items-center gap-4 py-6">
              <ProgressRing
                value={exec.progress / 100}
                size={96}
                strokeWidth={7}
                color={
                  isComplete ? "var(--color-success)" :
                  isFailed ? "var(--color-error)" :
                  "var(--color-brand-400)"
                }
                label={`${exec.progress}%`}
              />
              <div className="text-center">
                <Badge
                  variant={
                    isComplete ? "success" :
                    isFailed ? "error" :
                    isRunning ? "brand" : "default"
                  }
                  className="mb-1"
                >
                  {isRunning && (
                    <motion.span
                      animate={{ opacity: [1, 0.4, 1] }}
                      transition={{ duration: 1.2, repeat: Infinity }}
                      className="inline-block w-1.5 h-1.5 rounded-full bg-current mr-1"
                    />
                  )}
                  {exec.status.replace("_", " ").replace(/\b\w/g, (c) => c.toUpperCase())}
                </Badge>
                {exec.startedAt && (
                  <p className="text-[10px] text-[var(--color-text-disabled)] tabular-nums">
                    Started: {new Date(exec.startedAt).toLocaleTimeString()}
                  </p>
                )}
                {exec.completedAt && (
                  <p className="text-[10px] text-[var(--color-text-disabled)] tabular-nums">
                    Completed: {new Date(exec.completedAt).toLocaleTimeString()}
                  </p>
                )}
              </div>

              {/* Evidence / Validation links */}
              {exec.evidenceIds.length > 0 && (
                <div className="w-full space-y-1">
                  <p className="text-[10px] text-[var(--color-text-tertiary)] uppercase tracking-wide font-semibold">Evidence Created</p>
                  {exec.evidenceIds.map((id) => (
                    <div key={id} className="flex items-center gap-1.5">
                      <CheckCircle2 size={11} className="text-[var(--color-success)]" />
                      <span className="text-[11px] font-mono text-[var(--color-brand-300)]">{id}</span>
                    </div>
                  ))}
                </div>
              )}
              {exec.validationIds.length > 0 && (
                <div className="w-full space-y-1">
                  <p className="text-[10px] text-[var(--color-text-tertiary)] uppercase tracking-wide font-semibold">Validation Initiated</p>
                  {exec.validationIds.map((id) => (
                    <div key={id} className="flex items-center gap-1.5">
                      <CheckCircle2 size={11} className="text-[var(--color-success)]" />
                      <span className="text-[11px] font-mono text-[var(--color-brand-300)]">{id}</span>
                    </div>
                  ))}
                </div>
              )}
            </Card>

            {/* Lifecycle timeline */}
            <Card padding="md" className="space-y-3">
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Lifecycle</h3>
              <ProgressTimeline events={exec.lifecycle} />
            </Card>
          </div>

          {/* Right: Streaming logs */}
          <div className="lg:col-span-2">
            <Card padding="none" className="flex flex-col h-full min-h-[500px]">
              <div className="flex items-center justify-between px-4 py-3 border-b border-[var(--color-border-subtle)]">
                <div className="flex items-center gap-2">
                  <Terminal size={14} className="text-[var(--color-brand-400)]" />
                  <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Execution Log</h3>
                  <Badge variant="default" className="text-[9px] tabular-nums">{exec.logs.length} entries</Badge>
                </div>
                <div className="flex items-center gap-2">
                  <div className="flex gap-1.5">
                    {(["success", "info", "warn", "error"] as const).map((level) => {
                      const cfg = LOG_LEVEL_CONFIG[level];
                      const count = exec.logs.filter((l) => l.level === level).length;
                      if (count === 0) return null;
                      return (
                        <div key={level} className="flex items-center gap-1">
                          <div className={cn("w-1.5 h-1.5 rounded-full", cfg.dot)} />
                          <span className="text-[10px] tabular-nums text-[var(--color-text-disabled)]">{count}</span>
                        </div>
                      );
                    })}
                  </div>
                  <button
                    onClick={() => setShowLogs(!showLogs)}
                    className="text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)] transition-colors"
                  >
                    {showLogs ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                  </button>
                </div>
              </div>

              <AnimatePresence>
                {showLogs && (
                  <motion.div
                    initial={{ height: 0 }}
                    animate={{ height: "auto" }}
                    exit={{ height: 0 }}
                    className="overflow-hidden flex-1"
                  >
                    <div
                      ref={logsRef}
                      className="h-[460px] overflow-y-auto p-4 bg-[var(--color-surface-0)] rounded-b-[var(--radius-lg)]"
                    >
                      {exec.logs.length === 0 ? (
                        <p className="text-xs text-[var(--color-text-disabled)] font-mono">Waiting for logs…</p>
                      ) : (
                        exec.logs.map((entry, idx) => (
                          <LogLine key={entry.id} entry={entry} index={idx} />
                        ))
                      )}
                      {isRunning && (
                        <motion.div
                          animate={{ opacity: [1, 0, 1] }}
                          transition={{ duration: 1, repeat: Infinity }}
                          className="flex items-center gap-1.5 mt-1 font-mono text-[11px] text-[var(--color-text-disabled)]"
                        >
                          <span>▌</span>
                        </motion.div>
                      )}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </Card>
          </div>
        </div>
      )}

      {/* Launch prompt if not started */}
      {!exec && !hasStarted && (
        <Card padding="lg" className="text-center space-y-4">
          <div className="flex justify-center">
            <div className="h-16 w-16 rounded-full bg-[var(--color-brand-500)]/10 flex items-center justify-center">
              <Play size={28} className="text-[var(--color-brand-400)]" />
            </div>
          </div>
          <div>
            <h3 className="text-lg font-semibold text-[var(--color-text-primary)]">Ready to Launch</h3>
            <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
              Dataset qualification passed. Click Launch to begin the experiment execution.
            </p>
          </div>
          <Button variant="primary" size="lg" onClick={handleLaunch} isLoading={isLaunching}>
            <Play size={16} />
            Launch Experiment
          </Button>
        </Card>
      )}

      {/* Footer nav */}
      <div className="flex items-center justify-between pt-2">
        <Button variant="ghost" size="md" onClick={goPrevious}>← Back to Qualification</Button>
        {isComplete && (
          <Button
            variant="primary"
            size="md"
            onClick={() => { markStepComplete("execution"); goNext(); }}
          >
            Review Evidence →
          </Button>
        )}
      </div>
    </motion.div>
  );
}
