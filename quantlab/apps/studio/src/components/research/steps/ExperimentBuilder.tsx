"use client";

import { useEffect, useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  Database, Sliders, Zap, Shield, Clock, ChevronRight,
  CheckSquare, Square, Settings, Info, ToggleLeft, ToggleRight,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Card, Badge } from "@/components/design-system";
import { useResearchStore } from "@/lib/store/research";
import { experimentConfigService } from "@/lib/mock/services.research";
import { datasetService } from "@/lib/mock/services";
import { MOCK_FEATURES, MOCK_PARAMETERS } from "@/lib/mock/research";
import type { FeatureConfig, ExperimentParameter, ValidationProfile } from "@/types/research";
import type { Dataset } from "@/types";

const PROFILE_CONFIGS: Record<ValidationProfile, { label: string; description: string; color: string; badge: "default" | "brand" | "info" | "success" | "warning" }> = {
  exploratory: { label: "Exploratory", description: "Faster, lenient validation — for initial investigation", color: "text-[var(--color-text-secondary)]", badge: "default" },
  standard: { label: "Standard", description: "Balanced rigour and speed — recommended baseline", color: "text-[var(--color-info)]", badge: "info" },
  rigorous: { label: "Rigorous", description: "Full statistical validation with multiple testing corrections", color: "text-[var(--color-brand-300)]", badge: "brand" },
  production: { label: "Production", description: "Maximum rigour — required before live deployment", color: "text-[var(--color-success)]", badge: "success" },
};

function SectionHeader({ icon, title, description }: { icon: React.ReactNode; title: string; description?: string }) {
  return (
    <div className="flex items-start gap-2.5 pb-3 border-b border-[var(--color-border-subtle)]">
      <div className="mt-0.5">{icon}</div>
      <div>
        <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">{title}</h3>
        {description && <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5">{description}</p>}
      </div>
    </div>
  );
}

export function ExperimentBuilder() {
  const { hypothesis, experimentConfig, setExperimentConfig, markStepComplete, goNext, goPrevious } = useResearchStore();

  // Local state
  const [selectedDatasets, setSelectedDatasets] = useState<string[]>(experimentConfig?.datasetIds ?? ["DS-2026-001", "DS-2026-007"]);
  const [features, setFeatures] = useState<FeatureConfig[]>(experimentConfig?.features ?? MOCK_FEATURES);
  const [parameters, setParameters] = useState<ExperimentParameter[]>(experimentConfig?.parameters ?? MOCK_PARAMETERS);
  const [profile, setProfile] = useState<ValidationProfile>(experimentConfig?.validationProfile ?? "rigorous");
  const [startDate, setStartDate] = useState(experimentConfig?.startDate ?? "2020-01-01");
  const [endDate, setEndDate] = useState(experimentConfig?.endDate ?? "2025-12-31");

  // Data fetching
  const { data: datasetsResp } = useQuery({
    queryKey: ["datasets"],
    queryFn: () => datasetService.list(),
  });
  const datasets = datasetsResp?.data ?? [];

  const { data: estimate, refetch: refetchEstimate } = useQuery({
    queryKey: ["execution-estimate", experimentConfig?.id],
    queryFn: () => experimentConfigService.getExecutionEstimate(experimentConfig?.id ?? "cfg-001"),
    enabled: !!experimentConfig?.id,
  });

  const toggleDataset = (id: string) => {
    setSelectedDatasets((prev) =>
      prev.includes(id) ? prev.filter((d) => d !== id) : [...prev, id]
    );
  };

  const toggleFeature = (id: string) => {
    setFeatures((prev) =>
      prev.map((f) => (f.id === id ? { ...f, enabled: !f.enabled } : f))
    );
  };

  const updateParam = (id: string, value: number | string | boolean) => {
    setParameters((prev) =>
      prev.map((p) => (p.id === id ? { ...p, value } : p))
    );
  };

  const handleContinue = async () => {
    const config = await experimentConfigService.create({
      hypothesisId: hypothesis?.id ?? "HYP-2026-001",
      title: `Experiment for ${hypothesis?.title ?? "Research"}`,
      description: "Configured via Experiment Builder",
      datasetIds: selectedDatasets,
      features: features.filter((f) => f.enabled),
      parameters,
      validationProfile: profile,
      priority: "normal",
      startDate,
      endDate,
      lookbackDays: 252,
      walkthroughPeriods: 4,
    });
    setExperimentConfig(config);
    markStepComplete("experiment");
    goNext();
  };

  const enabledFeatures = features.filter((f) => f.enabled);

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="space-y-5 max-w-4xl"
    >
      <div>
        <h2 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
          <Settings size={20} className="text-[var(--color-brand-400)]" />
          Experiment Builder
        </h2>
        <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
          Configure datasets, features, parameters, and validation profile for the experiment.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Left column: Main configuration */}
        <div className="lg:col-span-2 space-y-4">
          {/* Dataset Selector */}
          <Card padding="md" className="space-y-3">
            <SectionHeader
              icon={<Database size={15} className="text-[var(--color-brand-400)]" />}
              title="Dataset Selection"
              description="Choose datasets for this experiment. Selected datasets will be qualified before execution."
            />
            <div className="space-y-2">
              {datasets.map((ds) => {
                const selected = selectedDatasets.includes(ds.id);
                return (
                  <motion.button
                    key={ds.id}
                    type="button"
                    onClick={() => toggleDataset(ds.id)}
                    whileHover={{ scale: 1.005 }}
                    whileTap={{ scale: 0.995 }}
                    className={cn(
                      "w-full text-left rounded-[var(--radius-md)] border p-3 transition-all duration-200",
                      selected
                        ? "border-[var(--color-brand-500)]/60 bg-[var(--color-brand-500)]/8"
                        : "border-[var(--color-border)] bg-[var(--color-surface-2)] hover:border-[var(--color-border)]"
                    )}
                  >
                    <div className="flex items-start gap-2.5">
                      {selected ? (
                        <CheckSquare size={15} className="text-[var(--color-brand-400)] mt-0.5 shrink-0" />
                      ) : (
                        <Square size={15} className="text-[var(--color-text-disabled)] mt-0.5 shrink-0" />
                      )}
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="text-xs font-semibold text-[var(--color-text-primary)]">{ds.name}</span>
                          <Badge variant={ds.status === "active" ? "success" : "warning"} className="text-[9px]">{ds.status}</Badge>
                          <span className="text-[10px] font-mono text-[var(--color-text-tertiary)]">{ds.id}</span>
                        </div>
                        <p className="text-[11px] text-[var(--color-text-tertiary)] mt-0.5 truncate">{ds.description}</p>
                        <div className="flex gap-3 mt-1">
                          <span className="text-[10px] text-[var(--color-text-disabled)]">{ds.format}</span>
                          <span className="text-[10px] text-[var(--color-text-disabled)]">{ds.startDate} → {ds.endDate}</span>
                        </div>
                      </div>
                    </div>
                  </motion.button>
                );
              })}
            </div>
          </Card>

          {/* Feature Selector */}
          <Card padding="md" className="space-y-3">
            <SectionHeader
              icon={<Zap size={15} className="text-[var(--color-warning)]" />}
              title="Feature Engineering"
              description={`${enabledFeatures.length} of ${features.length} features enabled`}
            />
            <div className="space-y-2">
              {features.map((feat) => (
                <div key={feat.id} className={cn(
                  "flex items-center justify-between rounded-[var(--radius-md)] border p-3 transition-all duration-200",
                  feat.enabled
                    ? "border-[var(--color-warning)]/40 bg-[var(--color-warning)]/5"
                    : "border-[var(--color-border)] bg-[var(--color-surface-2)] opacity-60"
                )}>
                  <div className="flex items-start gap-2.5 min-w-0">
                    <button
                      type="button"
                      onClick={() => toggleFeature(feat.id)}
                      className="mt-0.5 shrink-0 text-[var(--color-text-secondary)] hover:text-[var(--color-brand-400)] transition-colors"
                    >
                      {feat.enabled ? (
                        <ToggleRight size={18} className="text-[var(--color-warning)]" />
                      ) : (
                        <ToggleLeft size={18} />
                      )}
                    </button>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-[var(--color-text-primary)]">{feat.name}</span>
                        <Badge variant="default" className="text-[9px]">{feat.category}</Badge>
                      </div>
                      <p className="text-[11px] text-[var(--color-text-tertiary)] mt-0.5">{feat.description}</p>
                    </div>
                  </div>
                  <div className="shrink-0 text-[10px] font-mono text-[var(--color-text-disabled)] text-right">
                    {Object.entries(feat.parameters).map(([k, v]) => (
                      <div key={k}>{k}: {String(v)}</div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* Parameters */}
          <Card padding="md" className="space-y-3">
            <SectionHeader
              icon={<Sliders size={15} className="text-[var(--color-info)]" />}
              title="Experiment Parameters"
              description="Configure execution parameters. Values will be locked before OOS evaluation."
            />
            <div className="space-y-3">
              {parameters.filter((p) => p.type === "number").map((param) => (
                <div key={param.id} className="grid grid-cols-[1fr_120px] gap-3 items-start">
                  <div>
                    <label className="block text-xs font-medium text-[var(--color-text-secondary)]">{param.name}</label>
                    <p className="text-[10px] text-[var(--color-text-disabled)] mt-0.5">{param.description}</p>
                  </div>
                  <div className="space-y-1">
                    <input
                      type="number"
                      value={param.value as number}
                      onChange={(e) => updateParam(param.id, parseFloat(e.target.value))}
                      min={param.min}
                      max={param.max}
                      step={param.name.includes("%") ? 0.5 : 1}
                      className={cn(
                        "w-full rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)]",
                        "px-3 py-1.5 text-sm text-[var(--color-text-primary)] tabular-nums",
                        "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                      )}
                    />
                    {param.min !== undefined && param.max !== undefined && (
                      <p className="text-[10px] text-[var(--color-text-disabled)]">Range: {param.min}–{param.max}</p>
                    )}
                  </div>
                </div>
              ))}

              {/* Date range */}
              <div className="grid grid-cols-2 gap-3 pt-2 border-t border-[var(--color-border-subtle)]">
                <div>
                  <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1">Start Date</label>
                  <input
                    type="date"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    className={cn(
                      "w-full rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)]",
                      "px-3 py-1.5 text-sm text-[var(--color-text-primary)]",
                      "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                    )}
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1">End Date</label>
                  <input
                    type="date"
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                    className={cn(
                      "w-full rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)]",
                      "px-3 py-1.5 text-sm text-[var(--color-text-primary)]",
                      "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
                    )}
                  />
                </div>
              </div>
            </div>
          </Card>
        </div>

        {/* Right column: Validation profile + Summary */}
        <div className="space-y-4">
          {/* Validation Profile */}
          <Card padding="md" className="space-y-3">
            <SectionHeader
              icon={<Shield size={15} className="text-[var(--color-success)]" />}
              title="Validation Profile"
            />
            <div className="space-y-2">
              {(Object.entries(PROFILE_CONFIGS) as [ValidationProfile, typeof PROFILE_CONFIGS[ValidationProfile]][]).map(([key, cfg]) => (
                <button
                  key={key}
                  type="button"
                  onClick={() => setProfile(key)}
                  className={cn(
                    "w-full text-left rounded-[var(--radius-md)] border p-2.5 transition-all duration-200",
                    profile === key
                      ? "border-[var(--color-brand-500)]/60 bg-[var(--color-brand-500)]/8"
                      : "border-[var(--color-border)] bg-[var(--color-surface-2)] hover:bg-[var(--color-surface-3)]"
                  )}
                >
                  <div className="flex items-center justify-between">
                    <span className={cn("text-xs font-semibold", profile === key ? "text-[var(--color-brand-300)]" : "text-[var(--color-text-primary)]")}>{cfg.label}</span>
                    <Badge variant={profile === key ? "brand" : "default"} className="text-[9px]">{key}</Badge>
                  </div>
                  <p className="text-[10px] text-[var(--color-text-tertiary)] mt-0.5 leading-snug">{cfg.description}</p>
                </button>
              ))}
            </div>
          </Card>

          {/* Execution Estimate */}
          <Card padding="md" className="space-y-3">
            <SectionHeader
              icon={<Clock size={15} className="text-[var(--color-brand-400)]" />}
              title="Execution Estimate"
            />
            {estimate ? (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-[var(--color-text-secondary)]">Estimated Duration</span>
                  <span className="text-sm font-semibold tabular-nums text-[var(--color-text-primary)]">{estimate.durationMinutes} min</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-xs text-[var(--color-text-secondary)]">Resource Units</span>
                  <span className="text-sm font-semibold tabular-nums text-[var(--color-text-primary)]">{estimate.resourceUnits}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-xs text-[var(--color-text-secondary)]">Confidence</span>
                  <Badge variant={estimate.confidence === "high" ? "success" : "warning"} className="text-[9px]">{estimate.confidence}</Badge>
                </div>
                {estimate.warnings.map((w, i) => (
                  <p key={i} className="text-[10px] text-[var(--color-warning)] bg-[var(--color-warning)]/8 rounded p-2">{w}</p>
                ))}
              </div>
            ) : (
              <p className="text-xs text-[var(--color-text-tertiary)]">Configure your experiment to see an estimate.</p>
            )}
          </Card>

          {/* Config Summary */}
          <Card padding="md" className="space-y-2">
            <SectionHeader
              icon={<Info size={15} className="text-[var(--color-text-secondary)]" />}
              title="Configuration Summary"
            />
            <div className="space-y-1.5 text-xs">
              <div className="flex justify-between">
                <span className="text-[var(--color-text-tertiary)]">Datasets</span>
                <span className="font-medium text-[var(--color-text-primary)]">{selectedDatasets.length} selected</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--color-text-tertiary)]">Features</span>
                <span className="font-medium text-[var(--color-text-primary)]">{enabledFeatures.length} enabled</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--color-text-tertiary)]">Period</span>
                <span className="font-medium tabular-nums text-[var(--color-text-primary)]">{startDate} → {endDate}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--color-text-tertiary)]">Profile</span>
                <Badge variant="brand" className="text-[9px]">{profile}</Badge>
              </div>
              <div className="flex justify-between">
                <span className="text-[var(--color-text-tertiary)]">Walk-forward</span>
                <span className="font-medium text-[var(--color-text-primary)]">4 periods</span>
              </div>
            </div>
          </Card>
        </div>
      </div>

      {/* Footer actions */}
      <div className="flex items-center justify-between pt-2">
        <Button variant="ghost" size="md" onClick={goPrevious}>
          ← Back to Hypothesis
        </Button>
        <Button
          variant="primary"
          size="md"
          onClick={handleContinue}
          disabled={selectedDatasets.length === 0}
        >
          Continue to Dataset Qualification →
        </Button>
      </div>
    </motion.div>
  );
}
