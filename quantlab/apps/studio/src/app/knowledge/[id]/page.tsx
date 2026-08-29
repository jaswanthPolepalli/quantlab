"use client";

import { use } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import {
  ArrowLeft, TrendingUp, TrendingDown, BookOpen, Database, FlaskConical,
  ShieldCheck, Lightbulb, AlertTriangle, Calendar, User
} from "lucide-react";
import Link from "next/link";
import { cn, formatDate, formatPercent } from "@/lib/utils";
import { knowledgeExplorerService, researchProgramService, hypothesisService } from "@/lib/mock/services.knowledge";
import { Button } from "@/components/design-system/Button";
import { Badge, StatusBadge } from "@/components/design-system/Badge";
import { ProgressRing } from "@/components/design-system/ProgressRing";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/design-system/Card";
import { Skeleton } from "@/components/design-system/Skeleton";
import { ErrorState } from "@/components/design-system/EmptyState";
import { ConfidenceTimeline } from "@/components/knowledge/ConfidenceTimeline";
import { RecommendationPanel } from "@/components/knowledge/RecommendationPanel";
import { ContradictionPanel } from "@/components/knowledge/ContradictionPanel";
import { ResearchProgramBadge } from "@/components/knowledge/ResearchProgramBadge";
import { KnowledgeCard } from "@/components/knowledge/KnowledgeCard";

interface Params { id: string }

const CONFIDENCE_COLOR = (c: number) =>
  c >= 0.85 ? "oklch(0.65 0.18 150)" : c >= 0.65 ? "oklch(0.62 0.18 240)" : "oklch(0.72 0.18 70)";

export default function KnowledgeDetailPage({ params }: { params: Promise<Params> }) {
  const { id } = use(params);

  const { data, isLoading, error } = useQuery({
    queryKey: ["knowledge-detail", id],
    queryFn: () => knowledgeExplorerService.getById(id),
  });

  const { data: programs = [] } = useQuery({
    queryKey: ["research-programs"],
    queryFn: () => researchProgramService.list(),
    staleTime: 60_000,
  });

  const programMap = Object.fromEntries(programs.map((p) => [p.id, p]));

  const { data: hypotheses = [] } = useQuery({
    queryKey: ["knowledge-hypotheses", id],
    queryFn: () => hypothesisService.getByKnowledge(id),
    enabled: !!id,
  });

  if (isLoading) {
    return (
      <div className="p-6 space-y-6 max-w-[1100px] mx-auto">
        <Skeleton className="h-8 w-64" />
        <div className="grid grid-cols-3 gap-6">
          <div className="col-span-2 space-y-4">
            {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-32" />)}
          </div>
          <Skeleton className="h-96" />
        </div>
      </div>
    );
  }

  if (error || !data) {
    return <ErrorState message="Knowledge entity not found." />;
  }

  const { knowledge: k, relatedKnowledge, contradictions } = data;
  const program = programMap[k.researchProgramId];
  const supportingHyps = hypotheses.filter((h) => k.supportingHypotheses.includes(h.id));
  const contradictingHyps = hypotheses.filter((h) => k.contradictingHypotheses.includes(h.id));

  return (
    <div className="p-6 space-y-6 max-w-[1200px] mx-auto" aria-label={`Knowledge detail: ${k.title}`}>
      {/* ── Breadcrumb + Back ── */}
      <div className="flex items-center gap-2 text-sm text-[var(--color-text-tertiary)]">
        <Link href="/knowledge">
          <Button variant="ghost" size="sm" className="gap-1.5 -ml-2">
            <ArrowLeft size={13} />
            Knowledge Library
          </Button>
        </Link>
        <span>/</span>
        <span className="font-mono text-[var(--color-text-secondary)]">{k.id}</span>
      </div>

      {/* ── Hero Header ── */}
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="rounded-[var(--radius-xl)] border border-[var(--color-border)] bg-[var(--color-surface-1)] p-6"
      >
        <div className="flex items-start gap-6">
          <div className="flex-1 min-w-0 space-y-3">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-mono text-[11px] text-[var(--color-text-tertiary)]">{k.id}</span>
              <StatusBadge status={k.status} />
              {program && <ResearchProgramBadge program={program} size="sm" />}
              {(k.contradictingEvidence.length > 0 || k.contradictingHypotheses.length > 0) && (
                <span className="inline-flex items-center gap-1 text-[11px] text-[var(--color-warning)] bg-[var(--color-warning)]/10 border border-[var(--color-warning)]/20 rounded-full px-2 py-0.5">
                  <AlertTriangle size={11} /> Has contradictions
                </span>
              )}
            </div>

            <h1 className="text-xl font-bold text-[var(--color-text-primary)] leading-snug">
              {k.title}
            </h1>

            <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed max-w-prose">
              {k.summary}
            </p>

            <div className="flex items-center gap-6 text-sm flex-wrap">
              <div className="flex items-center gap-1.5 text-[var(--color-success)]">
                <TrendingUp size={14} />
                <span className="font-semibold">{k.supportingEvidence.length}</span>
                <span className="text-[var(--color-text-tertiary)] text-xs">supporting</span>
              </div>
              <div className="flex items-center gap-1.5 text-[var(--color-error)]">
                <TrendingDown size={14} />
                <span className="font-semibold">{k.contradictingEvidence.length + k.contradictingHypotheses.length}</span>
                <span className="text-[var(--color-text-tertiary)] text-xs">contradicting</span>
              </div>
              <div className="flex items-center gap-1.5 text-[var(--color-text-tertiary)]">
                <BookOpen size={14} />
                <span className="font-semibold text-[var(--color-text-primary)]">{k.citations}</span>
                <span className="text-xs">citations</span>
              </div>
              <div className="flex items-center gap-1.5 text-[var(--color-text-tertiary)]">
                <Calendar size={14} />
                <span className="text-xs">{formatDate(k.createdAt)}</span>
              </div>
              <div className="flex items-center gap-1.5 text-[var(--color-text-tertiary)]">
                <User size={14} />
                <span className="text-xs">{k.researcherId}</span>
              </div>
            </div>

            {/* Tags */}
            <div className="flex flex-wrap gap-1.5" aria-label="Tags">
              {k.tags.map((tag) => (
                <Badge key={tag} variant="outline" className="text-[11px]">
                  {tag}
                </Badge>
              ))}
            </div>
          </div>

          {/* Confidence ring */}
          <div className="flex flex-col items-center gap-2 shrink-0">
            <ProgressRing
              value={k.confidence}
              size={88}
              strokeWidth={7}
              label={`${(k.confidence * 100).toFixed(0)}%`}
              color={CONFIDENCE_COLOR(k.confidence)}
            />
            <span className="text-[11px] text-[var(--color-text-tertiary)]">Confidence</span>
          </div>
        </div>
      </motion.div>

      {/* ── Main Grid ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: main content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Supporting Hypotheses */}
          <Card padding="none" aria-labelledby="supporting-hyp">
            <CardHeader className="px-5 py-4">
              <CardTitle id="supporting-hyp" className="flex items-center gap-2">
                <TrendingUp size={14} className="text-[var(--color-success)]" />
                Supporting Hypotheses ({supportingHyps.length})
              </CardTitle>
            </CardHeader>
            {supportingHyps.length > 0 ? (
              <ul className="divide-y divide-[var(--color-border-subtle)]" aria-label="Supporting hypotheses">
                {supportingHyps.map((h) => (
                  <li key={h.id} className="px-5 py-3 flex items-start gap-3">
                    <span className="mt-1 h-2 w-2 rounded-full bg-[var(--color-success)] shrink-0" />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-0.5 flex-wrap">
                        <span className="font-mono text-[10px] text-[var(--color-text-tertiary)]">{h.id}</span>
                        <StatusBadge status={h.status} />
                        <span className="text-[11px] font-medium tabular-nums"
                          style={{ color: h.confidence >= 0.75 ? "var(--color-success)" : "var(--color-warning)" }}>
                          {formatPercent(h.confidence)}
                        </span>
                      </div>
                      <p className="text-[12px] font-medium text-[var(--color-text-primary)] leading-snug">{h.title}</p>
                      <p className="text-[11px] text-[var(--color-text-secondary)] mt-0.5 leading-snug line-clamp-2">{h.description}</p>
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <div className="px-5 py-6 text-center text-[11px] text-[var(--color-text-disabled)]">
                No supporting hypotheses linked
              </div>
            )}
          </Card>

          {/* Contradicting Hypotheses */}
          {contradictingHyps.length > 0 && (
            <Card padding="none" aria-labelledby="contradicting-hyp">
              <CardHeader className="px-5 py-4">
                <CardTitle id="contradicting-hyp" className="flex items-center gap-2">
                  <TrendingDown size={14} className="text-[var(--color-error)]" />
                  Contradicting Hypotheses ({contradictingHyps.length})
                </CardTitle>
              </CardHeader>
              <ul className="divide-y divide-[var(--color-border-subtle)]" aria-label="Contradicting hypotheses">
                {contradictingHyps.map((h) => (
                  <li key={h.id} className="px-5 py-3 flex items-start gap-3">
                    <span className="mt-1 h-2 w-2 rounded-full bg-[var(--color-error)] shrink-0" />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-0.5 flex-wrap">
                        <span className="font-mono text-[10px] text-[var(--color-text-tertiary)]">{h.id}</span>
                        <StatusBadge status={h.status} />
                      </div>
                      <p className="text-[12px] font-medium text-[var(--color-text-primary)] leading-snug">{h.title}</p>
                    </div>
                  </li>
                ))}
              </ul>
            </Card>
          )}

          {/* Supporting Evidence */}
          <Card padding="none" aria-labelledby="supporting-evid">
            <CardHeader className="px-5 py-4">
              <CardTitle id="supporting-evid" className="flex items-center gap-2">
                <FlaskConical size={14} className="text-[var(--color-brand-400)]" />
                Supporting Evidence ({k.supportingEvidence.length})
              </CardTitle>
            </CardHeader>
            <div className="px-5 py-3 flex flex-wrap gap-2">
              {k.supportingEvidence.map((evId) => (
                <Badge key={evId} variant="success" className="font-mono text-[10px]">{evId}</Badge>
              ))}
              {k.supportingEvidence.length === 0 && (
                <span className="text-[11px] text-[var(--color-text-disabled)]">No supporting evidence yet</span>
              )}
            </div>
          </Card>

          {/* Validation History */}
          {k.validationHistory.length > 0 && (
            <Card padding="none" aria-labelledby="validation-hist">
              <CardHeader className="px-5 py-4">
                <CardTitle id="validation-hist" className="flex items-center gap-2">
                  <ShieldCheck size={14} className="text-[var(--color-info)]" />
                  Validation History
                </CardTitle>
              </CardHeader>
              <ul className="divide-y divide-[var(--color-border-subtle)]" aria-label="Validation history">
                {k.validationHistory.map((v) => (
                  <li key={v.id} className="px-5 py-3 flex items-start gap-3">
                    <span
                      className={cn(
                        "mt-1 h-2.5 w-2.5 rounded-full shrink-0",
                        v.outcome === "passed" ? "bg-[var(--color-success)]" :
                        v.outcome === "failed" ? "bg-[var(--color-error)]" : "bg-[var(--color-warning)]"
                      )}
                      aria-label={v.outcome}
                    />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-3 mb-1">
                        <span className="text-[12px] font-semibold text-[var(--color-text-primary)] capitalize">
                          {v.type.replace(/_/g, " ")}
                        </span>
                        <StatusBadge status={v.outcome} />
                        <span className="text-[10px] text-[var(--color-text-disabled)] ml-auto">
                          {formatDate(v.date)}
                        </span>
                      </div>
                      <p className="text-[11px] text-[var(--color-text-secondary)] leading-snug">{v.notes}</p>
                      <span className={cn(
                        "text-[10px] font-semibold mt-0.5 inline-block",
                        v.confidenceDelta > 0 ? "text-[var(--color-success)]" : "text-[var(--color-error)]"
                      )}>
                        {v.confidenceDelta > 0 ? "+" : ""}{(v.confidenceDelta * 100).toFixed(0)}% confidence delta
                      </span>
                    </div>
                  </li>
                ))}
              </ul>
            </Card>
          )}

          {/* Contradictions */}
          {contradictions.length > 0 && (
            <Card padding="none" aria-labelledby="contradictions-section">
              <CardHeader className="px-5 py-4">
                <CardTitle id="contradictions-section" className="flex items-center gap-2">
                  <AlertTriangle size={14} className="text-[var(--color-warning)]" />
                  Contradictions ({contradictions.length})
                </CardTitle>
              </CardHeader>
              <div className="p-5">
                <ContradictionPanel contradictions={contradictions} />
              </div>
            </Card>
          )}

          {/* Related knowledge */}
          {relatedKnowledge.length > 0 && (
            <div>
              <h2 className="text-sm font-semibold text-[var(--color-text-secondary)] mb-3">
                Related Knowledge
              </h2>
              <div className="grid grid-cols-1 gap-3">
                {relatedKnowledge.slice(0, 3).map((rk, i) => (
                  <Link key={rk.id} href={`/knowledge/${rk.id}`}>
                    <KnowledgeCard
                      knowledge={rk}
                      program={programMap[rk.researchProgramId]}
                      index={i}
                    />
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right: sidebar */}
        <div className="space-y-6">
          {/* Confidence Evolution */}
          <Card padding="none" aria-labelledby="confidence-evo">
            <CardHeader className="px-5 py-4">
              <CardTitle id="confidence-evo">Confidence Evolution</CardTitle>
            </CardHeader>
            <div className="px-5 pb-5">
              <ConfidenceTimeline data={k.confidenceHistory} height={160} showMilestones />
            </div>
          </Card>

          {/* Related datasets */}
          {k.relatedDatasets.length > 0 && (
            <Card padding="none" aria-labelledby="related-datasets">
              <CardHeader className="px-5 py-4">
                <CardTitle id="related-datasets" className="flex items-center gap-2">
                  <Database size={13} className="text-[var(--color-text-tertiary)]" />
                  Related Datasets
                </CardTitle>
              </CardHeader>
              <div className="px-5 pb-5 flex flex-wrap gap-1.5">
                {k.relatedDatasets.map((dsId) => (
                  <Badge key={dsId} variant="outline" className="font-mono text-[10px]">{dsId}</Badge>
                ))}
              </div>
            </Card>
          )}

          {/* Recommendations */}
          {k.recommendations.length > 0 && (
            <Card padding="none" aria-labelledby="recommendations">
              <CardHeader className="px-5 py-4">
                <CardTitle id="recommendations" className="flex items-center gap-2">
                  <Lightbulb size={13} className="text-[var(--color-warning)]" />
                  Recommendations
                </CardTitle>
              </CardHeader>
              <div className="px-5 pb-5">
                <RecommendationPanel recommendations={k.recommendations} />
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
