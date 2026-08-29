"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowLeft, Network, Info } from "lucide-react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/design-system/Button";
import { Card } from "@/components/design-system/Card";
import { Badge } from "@/components/design-system/Badge";
import { Skeleton } from "@/components/design-system/Skeleton";
import { RelationshipGraph } from "@/components/evidence/RelationshipGraph";
import { EvidenceMetadataPanel } from "@/components/evidence/EvidenceMetadataPanel";
import { evidenceExplorerService } from "@/lib/mock/services.evidence";
import type { RelationshipKind } from "@/types/evidence";
import { cn } from "@/lib/utils";

const RELATIONSHIP_COLORS: Record<RelationshipKind, string> = {
  supports: "success",
  contradicts: "error",
  extends: "brand",
  duplicates: "warning",
  derived_from: "info",
};

export default function RelationshipsPage() {
  const router = useRouter();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [filterKind, setFilterKind] = useState<RelationshipKind | "all">("all");
  const [focusIds, setFocusIds] = useState<string[]>([]);

  const graphQuery = useQuery({
    queryKey: ["evidence-graph", focusIds],
    queryFn: () => evidenceExplorerService.getGraphData(focusIds.length > 0 ? focusIds : undefined),
  });

  const relsQuery = useQuery({
    queryKey: ["evidence-relationships", selectedId],
    queryFn: () => (selectedId ? evidenceExplorerService.getRelationships(selectedId) : Promise.resolve([])),
    enabled: !!selectedId,
  });

  const detailQuery = useQuery({
    queryKey: ["evidence-detail", selectedId],
    queryFn: () => (selectedId ? evidenceExplorerService.getById(selectedId) : null),
    enabled: !!selectedId,
  });

  const filteredEdges = filterKind === "all"
    ? (graphQuery.data?.edges ?? [])
    : (graphQuery.data?.edges ?? []).filter((e) => e.kind === filterKind);

  const stats = {
    nodes: graphQuery.data?.nodes.length ?? 0,
    edges: graphQuery.data?.edges.length ?? 0,
    filtered: filteredEdges.length,
  };

  return (
    <div className="p-6 space-y-5 max-w-[1600px] mx-auto h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="sm" onClick={() => router.back()}>
          <ArrowLeft size={14} /> Back
        </Button>
        <div className="flex-1">
          <h1 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
            <Network size={20} className="text-[var(--color-brand-400)]" />
            Relationship View
          </h1>
          <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5">
            {stats.nodes} evidence nodes · {stats.edges} relationships
          </p>
        </div>
        <div className="flex items-center gap-2">
          {focusIds.length > 0 && (
            <Button variant="ghost" size="sm" onClick={() => setFocusIds([])}>
              Show all
            </Button>
          )}
        </div>
      </div>

      {/* Relationship kind filter */}
      <div className="flex items-center gap-2 flex-wrap">
        <span className="text-xs text-[var(--color-text-disabled)]">Filter:</span>
        {(["all", "supports", "contradicts", "extends", "duplicates", "derived_from"] as const).map((kind) => (
          <button
            key={kind}
            onClick={() => setFilterKind(kind)}
            aria-pressed={filterKind === kind}
            className={cn(
              "px-2.5 py-1 rounded-full text-[10px] font-medium border transition-all capitalize",
              filterKind === kind
                ? "bg-[var(--color-brand-500)]/20 border-[var(--color-brand-500)]/50 text-[var(--color-brand-300)]"
                : "border-[var(--color-border)] text-[var(--color-text-tertiary)] hover:border-[var(--color-brand-500)]/30"
            )}
          >
            {kind}
          </button>
        ))}
        <span className="ml-auto text-xs text-[var(--color-text-disabled)]">
          Showing {stats.filtered} relationships
        </span>
      </div>

      {/* Main area */}
      <div className="flex-1 flex gap-4 min-h-0">
        {/* Graph */}
        <div className="flex-1 min-w-0">
          {graphQuery.isLoading ? (
            <Skeleton className="w-full h-full rounded-xl" />
          ) : (
            <RelationshipGraph
              nodes={graphQuery.data?.nodes ?? []}
              edges={filteredEdges}
              selectedId={selectedId ?? undefined}
              onSelectNode={(id) => setSelectedId(id === selectedId ? null : id)}
              height={600}
              className="w-full"
            />
          )}
        </div>

        {/* Side panel: selected node info */}
        {selectedId && (
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
            className="w-80 shrink-0 flex flex-col gap-3"
          >
            {detailQuery.data ? (
              <Card padding="none" className="flex-1 overflow-auto">
                <EvidenceMetadataPanel
                  evidence={detailQuery.data}
                  onClose={() => setSelectedId(null)}
                  mode="drawer"
                />
              </Card>
            ) : (
              <Card padding="md">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Skeleton key={i} className="h-8 mb-2 rounded" />
                ))}
              </Card>
            )}

            {/* Relationships for selected node */}
            {relsQuery.data && relsQuery.data.length > 0 && (
              <Card padding="md">
                <h3 className="text-xs font-semibold text-[var(--color-text-secondary)] mb-3 uppercase tracking-wider">
                  Relationships ({relsQuery.data.length})
                </h3>
                <div className="space-y-2 max-h-48 overflow-y-auto">
                  {relsQuery.data.map((rel) => {
                    const other = rel.sourceId === selectedId ? rel.targetId : rel.sourceId;
                    const direction = rel.sourceId === selectedId ? "→" : "←";
                    return (
                      <button
                        key={rel.id}
                        onClick={() => setSelectedId(other)}
                        className="w-full flex items-center gap-2 p-2 rounded-lg border border-[var(--color-border-subtle)] hover:bg-[var(--color-surface-2)] text-left transition-colors"
                      >
                        <span className="text-xs font-mono text-[var(--color-text-disabled)]">{direction}</span>
                        <Badge variant={(RELATIONSHIP_COLORS[rel.kind] ?? "default") as any} className="text-[9px] shrink-0">
                          {rel.kind}
                        </Badge>
                        <span className="text-xs font-mono text-[var(--color-text-primary)] truncate">{other}</span>
                        <span className="text-[10px] text-[var(--color-text-disabled)] ml-auto shrink-0">
                          {Math.round(rel.strength * 100)}%
                        </span>
                      </button>
                    );
                  })}
                </div>
              </Card>
            )}
          </motion.div>
        )}
      </div>

      {/* No selection hint */}
      {!selectedId && !graphQuery.isLoading && (
        <div className="flex items-center gap-2 text-xs text-[var(--color-text-disabled)] justify-center">
          <Info size={13} />
          Click a node to inspect its evidence record and relationships
        </div>
      )}
    </div>
  );
}
