"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowLeft, Network, Search } from "lucide-react";
import Link from "next/link";
import { graphService, knowledgeExplorerService } from "@/lib/mock/services.knowledge";
import { Button } from "@/components/design-system/Button";
import { Skeleton } from "@/components/design-system/Skeleton";
import { ErrorState } from "@/components/design-system/EmptyState";
import { KnowledgeGraph } from "@/components/knowledge/KnowledgeGraph";
import { KnowledgeSummaryPanel } from "@/components/knowledge/KnowledgeSummaryPanel";
import { cn } from "@/lib/utils";
import type { GraphNode } from "@/types/knowledge";

export default function KnowledgeGraphPage() {
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);
  const [focusNodeId, setFocusNodeId] = useState<string | undefined>();
  const [searchQuery, setSearchQuery] = useState("");

  const { data: graphData, isLoading, error } = useQuery({
    queryKey: ["knowledge-graph"],
    queryFn: () => graphService.getGraph(),
    staleTime: 300_000,
  });

  const { data: knowledgeDetail } = useQuery({
    queryKey: ["knowledge-detail-graph", selectedNode?.id],
    queryFn: () =>
      selectedNode?.type === "knowledge"
        ? knowledgeExplorerService.getById(selectedNode.id)
        : Promise.resolve(null),
    enabled: !!selectedNode && selectedNode.type === "knowledge",
  });

  const filteredNodes = graphData?.nodes.filter((n) =>
    !searchQuery || n.label.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const handleNodeClick = (node: GraphNode) => {
    setSelectedNode((prev) => (prev?.id === node.id ? null : node));
  };

  if (isLoading) {
    return (
      <div className="p-6">
        <Skeleton className="h-[600px]" />
      </div>
    );
  }

  if (error || !graphData) {
    return <ErrorState message="Failed to load knowledge graph." />;
  }

  return (
    <div className="flex h-full flex-col overflow-hidden">
      {/* Header */}
      <div className="shrink-0 border-b border-[var(--color-border)] px-6 py-4 flex items-center gap-4">
        <Link href="/knowledge">
          <Button variant="ghost" size="sm">
            <ArrowLeft size={13} /> Library
          </Button>
        </Link>
        <div className="flex items-center gap-2">
          <Network size={16} className="text-[var(--color-brand-400)]" />
          <h1 className="text-base font-bold text-[var(--color-text-primary)]">Knowledge Graph</h1>
        </div>
        <div className="text-xs text-[var(--color-text-tertiary)]">
          {graphData.nodes.length} nodes · {graphData.edges.length} edges
        </div>

        {/* Node search */}
        <div className="relative ml-auto w-48">
          <Search size={13} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-[var(--color-text-tertiary)]" />
          <input
            type="search"
            placeholder="Find node…"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className={cn(
              "w-full h-8 pl-8 pr-3 text-xs rounded-[var(--radius-md)] border border-[var(--color-border)]",
              "bg-[var(--color-surface-2)] text-[var(--color-text-primary)] placeholder:text-[var(--color-text-disabled)]",
              "focus:outline-none focus:ring-1 focus:ring-[var(--color-brand-400)]"
            )}
            aria-label="Search graph nodes"
          />
        </div>

        {/* Quick node list */}
        {searchQuery && filteredNodes && filteredNodes.length > 0 && (
          <div className="absolute top-16 right-6 z-30 w-64 rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-2)] shadow-[var(--shadow-panel)] max-h-48 overflow-y-auto" role="listbox" aria-label="Node search results">
            {filteredNodes.slice(0, 8).map((n) => (
              <button
                key={n.id}
                role="option"
                aria-selected={focusNodeId === n.id}
                className="w-full flex items-center gap-2 px-3 py-2 text-xs hover:bg-[var(--color-surface-3)] text-left"
                onClick={() => {
                  setFocusNodeId(n.id);
                  setSelectedNode(n);
                  setSearchQuery("");
                }}
              >
                <span
                  className="h-2 w-2 rounded-full shrink-0"
                  style={{ backgroundColor: n.color ?? "#6366f1" }}
                />
                <span className="text-[var(--color-text-secondary)] truncate">{n.label}</span>
                <span className="text-[var(--color-text-disabled)] ml-auto shrink-0 capitalize">
                  {n.type.replace("_", " ")}
                </span>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Graph + panel */}
      <div className="flex-1 flex min-h-0 overflow-hidden">
        <div className="flex-1 p-4 overflow-hidden">
          <KnowledgeGraph
            data={graphData}
            onNodeClick={handleNodeClick}
            focusNodeId={focusNodeId}
            highlightNeighbors
            className="h-full"
          />
        </div>

        {/* Detail panel for knowledge nodes */}
        {selectedNode?.type === "knowledge" && knowledgeDetail && (
          <KnowledgeSummaryPanel
            knowledge={knowledgeDetail.knowledge}
            onClose={() => setSelectedNode(null)}
            onViewDetail={(id) => { window.location.href = `/knowledge/${id}`; }}
          />
        )}

        {/* Info panel for non-knowledge nodes */}
        {selectedNode && selectedNode.type !== "knowledge" && (
          <motion.aside
            initial={{ opacity: 0, x: 24 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 24 }}
            className="w-72 shrink-0 border-l border-[var(--color-border)] bg-[var(--color-surface-1)] p-5 space-y-4"
          >
            <div>
              <div className="text-[10px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-1 capitalize">
                {selectedNode.type.replace("_", " ")}
              </div>
              <h2 className="text-sm font-semibold text-[var(--color-text-primary)] leading-snug">
                {selectedNode.label}
              </h2>
              <div className="font-mono text-[10px] text-[var(--color-text-tertiary)] mt-1">{selectedNode.id}</div>
            </div>
            {selectedNode.confidence !== undefined && (
              <div className="flex items-center gap-2">
                <div className="flex-1 h-1.5 rounded-full bg-[var(--color-surface-3)] overflow-hidden">
                  <div
                    className="h-full rounded-full"
                    style={{
                      width: `${selectedNode.confidence * 100}%`,
                      backgroundColor: selectedNode.confidence >= 0.85
                        ? "var(--color-success)"
                        : selectedNode.confidence >= 0.65
                        ? "var(--color-info)"
                        : "var(--color-warning)",
                    }}
                  />
                </div>
                <span className="text-xs tabular-nums text-[var(--color-text-secondary)]">
                  {(selectedNode.confidence * 100).toFixed(0)}%
                </span>
              </div>
            )}
            {selectedNode.status && (
              <div className="text-xs text-[var(--color-text-tertiary)] capitalize">
                Status: <span className="text-[var(--color-text-secondary)]">{selectedNode.status}</span>
              </div>
            )}
            <Button variant="ghost" size="sm" className="w-full" onClick={() => setSelectedNode(null)}>
              Dismiss
            </Button>
          </motion.aside>
        )}
      </div>
    </div>
  );
}
