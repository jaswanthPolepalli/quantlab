"use client";

import { useEffect, useCallback, useRef } from "react";
import { useForm, useFieldArray, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { motion, AnimatePresence } from "framer-motion";
import {
  Plus, Trash2, Save, Tag, Target, AlertTriangle,
  CheckCircle2, BookOpen, Lightbulb, ChevronDown, ChevronUp,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button, Badge, Card } from "@/components/design-system";
import { useResearchStore } from "@/lib/store/research";
import { hypothesisService } from "@/lib/mock/services.research";
import type { Hypothesis } from "@/types/research";

// ── Zod schema ────────────────────────────────────────────────────────────────

const schema = z.object({
  title: z.string().min(10, "Title must be at least 10 characters"),
  statement: z.string().min(50, "Statement must be at least 50 characters"),
  rationale: z.string().min(30, "Rationale must be at least 30 characters"),
  tags: z.array(z.object({ value: z.string() })),
  objectives: z.array(z.object({ id: z.string(), text: z.string().min(5, "Required") })),
  assumptions: z.array(z.object({ id: z.string(), text: z.string().min(5, "Required") })),
  successCriteria: z.array(z.object({
    id: z.string(),
    metric: z.string().min(2),
    threshold: z.string().min(1),
    direction: z.enum(["above", "below", "between"]),
  })),
  threatsToValidity: z.array(z.object({
    id: z.string(),
    category: z.enum(["internal", "external", "statistical", "construct"]),
    description: z.string().min(10),
    mitigation: z.string().min(10),
  })),
});

type FormValues = z.infer<typeof schema>;

function uid() { return `id-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`; }

// ── Section wrapper ───────────────────────────────────────────────────────────

interface SectionProps {
  title: string;
  icon: React.ReactNode;
  children: React.ReactNode;
  count?: number;
  collapsible?: boolean;
  defaultOpen?: boolean;
}

function Section({ title, icon, children, count, collapsible = false, defaultOpen = true }: SectionProps) {
  const [open, setOpen] = import("react").then ? [true, () => {}] : [true, () => {}];
  // Simplified – always open for collapsible without extra state hook nesting
  return (
    <Card padding="md" className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-[var(--color-brand-400)]">{icon}</span>
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">{title}</h3>
          {count !== undefined && (
            <Badge variant="default" className="text-[10px]">{count}</Badge>
          )}
        </div>
      </div>
      {children}
    </Card>
  );
}

// ── Field row ─────────────────────────────────────────────────────────────────

function FieldRow({ label, error, children }: { label: string; error?: string; children: React.ReactNode }) {
  return (
    <div className="space-y-1">
      <label className="block text-xs font-medium text-[var(--color-text-secondary)]">{label}</label>
      {children}
      {error && <p className="text-[10px] text-[var(--color-error)]">{error}</p>}
    </div>
  );
}

const inputCls = cn(
  "w-full rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)]",
  "px-3 py-2 text-sm text-[var(--color-text-primary)] placeholder:text-[var(--color-text-disabled)]",
  "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)] focus:border-[var(--color-brand-400)]",
  "transition-all duration-150"
);

const textareaCls = cn(inputCls, "resize-none leading-relaxed");

// ── Main component ────────────────────────────────────────────────────────────

export function HypothesisWorkspace() {
  const { hypothesis, setHypothesis, markStepComplete, goNext, setLastSavedAt } = useResearchStore();
  const saveTimerRef = useRef<ReturnType<typeof setTimeout>>();

  const {
    register,
    control,
    handleSubmit,
    watch,
    formState: { errors, isDirty, isSubmitting },
    reset,
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      title: hypothesis?.title ?? "",
      statement: hypothesis?.statement ?? "",
      rationale: hypothesis?.rationale ?? "",
      tags: (hypothesis?.tags ?? []).map((t) => ({ value: t })),
      objectives: hypothesis?.objectives ?? [{ id: uid(), text: "" }],
      assumptions: hypothesis?.assumptions ?? [{ id: uid(), text: "" }],
      successCriteria: hypothesis?.successCriteria ?? [
        { id: uid(), metric: "", threshold: "", direction: "above" },
      ],
      threatsToValidity: hypothesis?.threatsToValidity ?? [
        { id: uid(), category: "statistical", description: "", mitigation: "" },
      ],
    },
  });

  const { fields: tagFields, append: addTag, remove: removeTag } = useFieldArray({ control, name: "tags" });
  const { fields: objFields, append: addObj, remove: removeObj } = useFieldArray({ control, name: "objectives" });
  const { fields: assFields, append: addAss, remove: removeAss } = useFieldArray({ control, name: "assumptions" });
  const { fields: scFields, append: addSc, remove: removeSc } = useFieldArray({ control, name: "successCriteria" });
  const { fields: tvFields, append: addTv, remove: removeTv } = useFieldArray({ control, name: "threatsToValidity" });

  // Auto-save draft on change
  const formValues = watch();
  const autoSave = useCallback(() => {
    if (saveTimerRef.current) clearTimeout(saveTimerRef.current);
    saveTimerRef.current = setTimeout(() => {
      const mapped = mapFormToHypothesis(formValues);
      setHypothesis(mapped);
      setLastSavedAt(new Date().toISOString());
    }, 1500);
  }, [formValues, setHypothesis, setLastSavedAt]);

  useEffect(() => { autoSave(); }, [autoSave]);

  function mapFormToHypothesis(v: FormValues): Partial<Hypothesis> {
    return {
      title: v.title,
      statement: v.statement,
      rationale: v.rationale,
      tags: v.tags.map((t) => t.value).filter(Boolean),
      objectives: v.objectives,
      assumptions: v.assumptions,
      successCriteria: v.successCriteria,
      threatsToValidity: v.threatsToValidity,
    };
  }

  const onSaveDraft = async (values: FormValues) => {
    const mapped = mapFormToHypothesis(values);
    const id = hypothesis?.id ?? "";
    if (id) {
      await hypothesisService.saveDraft(id, mapped);
    }
    setHypothesis({ ...mapped, status: "draft" });
    setLastSavedAt(new Date().toISOString());
  };

  const onSubmit = async (values: FormValues) => {
    const mapped = mapFormToHypothesis(values);
    let saved: Partial<Hypothesis>;
    if (hypothesis?.id) {
      saved = (await hypothesisService.update(hypothesis.id, mapped)) ?? mapped;
    } else {
      saved = await hypothesisService.create({ ...mapped, researcherId: "res-001" });
    }
    setHypothesis(saved);
    markStepComplete("hypothesis");
    goNext();
  };

  const wordCount = (watch("statement") ?? "").split(/\s+/).filter(Boolean).length;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="space-y-5 max-w-3xl"
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
            <Lightbulb size={20} className="text-[var(--color-brand-400)]" />
            Hypothesis Workspace
          </h2>
          <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
            Formalise your research hypothesis with objectives, assumptions, success criteria, and threats to validity.
          </p>
        </div>
        <Button
          variant="ghost"
          size="sm"
          onClick={handleSubmit(onSaveDraft)}
          isLoading={isSubmitting}
          className="shrink-0"
        >
          <Save size={14} />
          Save Draft
        </Button>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        {/* Core hypothesis */}
        <Card padding="md" className="space-y-4">
          <div className="flex items-center gap-2 pb-2 border-b border-[var(--color-border-subtle)]">
            <BookOpen size={15} className="text-[var(--color-brand-400)]" />
            <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Research Hypothesis</h3>
          </div>

          <FieldRow label="Hypothesis Title" error={errors.title?.message}>
            <input
              {...register("title")}
              placeholder="A concise, testable title for your research hypothesis"
              className={inputCls}
            />
          </FieldRow>

          <FieldRow label="Hypothesis Statement" error={errors.statement?.message}>
            <textarea
              {...register("statement")}
              rows={5}
              placeholder="State the null and alternative hypotheses clearly. Include the proposed mechanism, the expected direction of effect, and the evaluation criteria."
              className={textareaCls}
            />
            <p className="text-[10px] text-[var(--color-text-disabled)] text-right mt-0.5">{wordCount} words</p>
          </FieldRow>

          <FieldRow label="Scientific Rationale" error={errors.rationale?.message}>
            <textarea
              {...register("rationale")}
              rows={4}
              placeholder="Explain the theoretical and empirical basis for this hypothesis. Cite relevant literature or prior internal research."
              className={textareaCls}
            />
          </FieldRow>

          {/* Tags */}
          <div className="space-y-2">
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] flex items-center gap-1.5">
              <Tag size={12} />
              Tags
            </label>
            <div className="flex flex-wrap gap-2">
              {tagFields.map((field, idx) => (
                <div key={field.id} className="flex items-center gap-1">
                  <input
                    {...register(`tags.${idx}.value`)}
                    placeholder="tag"
                    className={cn(inputCls, "h-7 py-0 px-2 text-xs w-24")}
                  />
                  <button
                    type="button"
                    onClick={() => removeTag(idx)}
                    className="text-[var(--color-text-disabled)] hover:text-[var(--color-error)] transition-colors"
                  >
                    <Trash2 size={12} />
                  </button>
                </div>
              ))}
              <Button type="button" variant="ghost" size="xs" onClick={() => addTag({ value: "" })}>
                <Plus size={11} /> Add tag
              </Button>
            </div>
          </div>
        </Card>

        {/* Objectives */}
        <Card padding="md" className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Target size={15} className="text-[var(--color-brand-400)]" />
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Objectives</h3>
              <Badge variant="default" className="text-[10px]">{objFields.length}</Badge>
            </div>
            <Button type="button" variant="ghost" size="xs" onClick={() => addObj({ id: uid(), text: "" })}>
              <Plus size={11} /> Add
            </Button>
          </div>
          <div className="space-y-2">
            {objFields.map((field, idx) => (
              <motion.div
                key={field.id}
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                className="flex items-start gap-2"
              >
                <span className="text-[10px] font-bold text-[var(--color-text-disabled)] pt-2.5 w-5 shrink-0">{idx + 1}.</span>
                <input
                  {...register(`objectives.${idx}.text`)}
                  placeholder="Specific, measurable research objective"
                  className={cn(inputCls, "flex-1")}
                />
                {objFields.length > 1 && (
                  <button type="button" onClick={() => removeObj(idx)} className="text-[var(--color-text-disabled)] hover:text-[var(--color-error)] transition-colors pt-2">
                    <Trash2 size={13} />
                  </button>
                )}
              </motion.div>
            ))}
          </div>
        </Card>

        {/* Assumptions */}
        <Card padding="md" className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <BookOpen size={15} className="text-[var(--color-info)]" />
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Assumptions</h3>
              <Badge variant="info" className="text-[10px]">{assFields.length}</Badge>
            </div>
            <Button type="button" variant="ghost" size="xs" onClick={() => addAss({ id: uid(), text: "" })}>
              <Plus size={11} /> Add
            </Button>
          </div>
          <div className="space-y-2">
            {assFields.map((field, idx) => (
              <motion.div key={field.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex items-start gap-2">
                <span className="text-[10px] font-bold text-[var(--color-text-disabled)] pt-2.5 w-5 shrink-0">{idx + 1}.</span>
                <input
                  {...register(`assumptions.${idx}.text`)}
                  placeholder="State a key assumption that the hypothesis depends upon"
                  className={cn(inputCls, "flex-1")}
                />
                {assFields.length > 1 && (
                  <button type="button" onClick={() => removeAss(idx)} className="text-[var(--color-text-disabled)] hover:text-[var(--color-error)] transition-colors pt-2">
                    <Trash2 size={13} />
                  </button>
                )}
              </motion.div>
            ))}
          </div>
        </Card>

        {/* Success Criteria */}
        <Card padding="md" className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <CheckCircle2 size={15} className="text-[var(--color-success)]" />
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Success Criteria</h3>
              <Badge variant="success" className="text-[10px]">{scFields.length}</Badge>
            </div>
            <Button
              type="button" variant="ghost" size="xs"
              onClick={() => addSc({ id: uid(), metric: "", threshold: "", direction: "above" })}
            >
              <Plus size={11} /> Add
            </Button>
          </div>
          <div className="space-y-3">
            {scFields.map((field, idx) => (
              <motion.div key={field.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="grid grid-cols-[1fr_120px_140px_32px] gap-2 items-start">
                <FieldRow label={idx === 0 ? "Metric" : ""} error={errors.successCriteria?.[idx]?.metric?.message}>
                  <input {...register(`successCriteria.${idx}.metric`)} placeholder="e.g. Sharpe Ratio" className={inputCls} />
                </FieldRow>
                <FieldRow label={idx === 0 ? "Threshold" : ""} error={errors.successCriteria?.[idx]?.threshold?.message}>
                  <input {...register(`successCriteria.${idx}.threshold`)} placeholder="1.2" className={inputCls} />
                </FieldRow>
                <FieldRow label={idx === 0 ? "Direction" : ""}>
                  <Controller
                    control={control}
                    name={`successCriteria.${idx}.direction`}
                    render={({ field: f }) => (
                      <select {...f} className={cn(inputCls, "cursor-pointer")}>
                        <option value="above">Above</option>
                        <option value="below">Below</option>
                        <option value="between">Between</option>
                      </select>
                    )}
                  />
                </FieldRow>
                <div className={idx === 0 ? "pt-5" : ""}>
                  {scFields.length > 1 && (
                    <button type="button" onClick={() => removeSc(idx)} className="text-[var(--color-text-disabled)] hover:text-[var(--color-error)] transition-colors h-9 flex items-center">
                      <Trash2 size={13} />
                    </button>
                  )}
                </div>
              </motion.div>
            ))}
          </div>
        </Card>

        {/* Threats to Validity */}
        <Card padding="md" className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <AlertTriangle size={15} className="text-[var(--color-warning)]" />
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">Threats to Validity</h3>
              <Badge variant="warning" className="text-[10px]">{tvFields.length}</Badge>
            </div>
            <Button
              type="button" variant="ghost" size="xs"
              onClick={() => addTv({ id: uid(), category: "statistical", description: "", mitigation: "" })}
            >
              <Plus size={11} /> Add
            </Button>
          </div>
          <div className="space-y-4">
            {tvFields.map((field, idx) => (
              <motion.div key={field.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="rounded-[var(--radius-md)] border border-[var(--color-border)] p-3 space-y-2">
                <div className="flex items-center justify-between">
                  <Controller
                    control={control}
                    name={`threatsToValidity.${idx}.category`}
                    render={({ field: f }) => (
                      <select {...f} className={cn(inputCls, "w-36 text-xs cursor-pointer")}>
                        <option value="statistical">Statistical</option>
                        <option value="internal">Internal</option>
                        <option value="external">External</option>
                        <option value="construct">Construct</option>
                      </select>
                    )}
                  />
                  {tvFields.length > 1 && (
                    <button type="button" onClick={() => removeTv(idx)} className="text-[var(--color-text-disabled)] hover:text-[var(--color-error)] transition-colors">
                      <Trash2 size={13} />
                    </button>
                  )}
                </div>
                <FieldRow label="Threat Description" error={errors.threatsToValidity?.[idx]?.description?.message}>
                  <textarea {...register(`threatsToValidity.${idx}.description`)} rows={2} placeholder="Describe the potential threat to validity" className={textareaCls} />
                </FieldRow>
                <FieldRow label="Mitigation Strategy" error={errors.threatsToValidity?.[idx]?.mitigation?.message}>
                  <textarea {...register(`threatsToValidity.${idx}.mitigation`)} rows={2} placeholder="How will this threat be mitigated?" className={textareaCls} />
                </FieldRow>
              </motion.div>
            ))}
          </div>
        </Card>

        {/* Submit */}
        <div className="flex items-center justify-end gap-3 pt-2">
          <Button type="button" variant="secondary" size="md" onClick={handleSubmit(onSaveDraft)} isLoading={isSubmitting}>
            <Save size={14} />
            Save Draft
          </Button>
          <Button type="submit" variant="primary" size="md" isLoading={isSubmitting}>
            Continue to Experiment Builder →
          </Button>
        </div>
      </form>
    </motion.div>
  );
}
