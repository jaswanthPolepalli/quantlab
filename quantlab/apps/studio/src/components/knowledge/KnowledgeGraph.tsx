"use client";

import { useRef, useState, useEffect, useCallback, useMemo } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ZoomIn, ZoomOut, Maximize2, Minimize2, RotateCcw, Map } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/design-system/Button";
import type { KnowledgeGraph as KnowledgeGraphData, GraphNode, GraphEdge, NodeType, EdgeType } from "@/types/knowledge";

interface KnowledgeGraphProps {
  data: KnowledgeGraphData;
  onNodeClick?: (node: GraphNode) => void;
  focusNodeId?: string;
  highlightNeighbors?: boolean;
  className?: string;
}

// ── Constants ─────────────────────────────────────────────────────────────────

const NODE_COLORS: Record<NodeType, string> = {
  knowledge: "#6366f1",
  evidence: "#10b981",
  experiment: "#f59e0b",
  hypothesis: "#8b5cf6",
  dataset: "#06b6d4",
  research_program: "#f97316",
};

const EDGE_COLORS: Record<EdgeType, string> = {
  supports: "#10b981",
  contradicts: "#ef4444",
  extends: "#6366f1",
  duplicates: "#94a3b8",
  derived_from: "#f59e0b",
};

const NODE_RADIUS: Record<NodeType, number> = {
  research_program: 22,
  knowledge: 16,
  hypothesis: 12,
  evidence: 10,
  experiment: 10,
  dataset: 8,
};

const LEGEND_ITEMS: { type: NodeType; label: string }[] = [
  { type: "knowledge", label: "Knowledge" },
  { type: "evidence", label: "Evidence" },
  { type: "experiment", label: "Experiment" },
  { type: "hypothesis", label: "Hypothesis" },
  { type: "dataset", label: "Dataset" },
  { type: "research_program", label: "Research Program" },
];

const EDGE_LEGEND: { type: EdgeType; label: string }[] = [
  { type: "supports", label: "Supports" },
  { type: "contradicts", label: "Contradicts" },
  { type: "extends", label: "Extends" },
  { type: "derived_from", label: "Derived From" },
];

// ── Tooltip ───────────────────────────────────────────────────────────────────

function NodeTooltip({ node, x, y }: { node: GraphNode; x: number; y: number }) {
  return (
    <motion.foreignObject
      x={x + 12}
      y={y - 20}
      width={200}
      height={80}
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      style={{ pointerEvents: "none", overflow: "visible" }}
    >
      <div className="rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)] px-2.5 py-2 shadow-[var(--shadow-panel)] text-[10px] space-y-0.5">
        <div className="font-semibold text-[var(--color-text-primary)] capitalize">{node.type.replace("_", " ")}</div>
        <div className="text-[var(--color-text-secondary)] leading-snug" style={{ wordBreak: "break-word" }}>
          {node.label}
        </div>
        {node.confidence !== undefined && (
          <div className="text-[var(--color-brand-300)] font-medium">
            Confidence: {(node.confidence * 100).toFixed(0)}%
          </div>
        )}
        {node.status && (
          <div className="text-[var(--color-text-tertiary)] capitalize">{node.status}</div>
        )}
      </div>
    </motion.foreignObject>
  );
}

// ── Main Graph ────────────────────────────────────────────────────────────────

export function KnowledgeGraph({
  data,
  onNodeClick,
  focusNodeId,
  highlightNeighbors = true,
  className,
}: KnowledgeGraphProps) {
  const svgRef = useRef<SVGSVGElement>(null);
  const [transform, setTransform] = useState({ x: 0, y: 0, scale: 1 });
  const [isPanning, setIsPanning] = useState(false);
  const [panStart, setPanStart] = useState({ x: 0, y: 0 });
  const [hoveredNode, setHoveredNode] = useState<GraphNode | null>(null);
  const [hoveredPos, setHoveredPos] = useState({ x: 0, y: 0 });
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);
  const [showMinimap, setShowMinimap] = useState(true);
  const [isFullscreen, setIsFullscreen] = useState(false);

  // Focus node externally
  useEffect(() => {
    if (focusNodeId) {
      const node = data.nodes.find((n) => n.id === focusNodeId);
      if (node && node.x !== undefined && node.y !== undefined) {
        setTransform({ x: 400 - node.x, y: 320 - node.y, scale: 1.2 });
        setSelectedNode(node);
      }
    }
  }, [focusNodeId, data.nodes]);

  // Compute neighbors
  const neighbors = useMemo(() => {
    if (!selectedNode || !highlightNeighbors) return new Set<string>();
    const set = new Set<string>();
    data.edges.forEach((e) => {
      if (e.source === selectedNode.id || e.target === selectedNode.id) {
        set.add(e.source);
        set.add(e.target);
      }
    });
    return set;
  }, [selectedNode, data.edges, highlightNeighbors]);

  // ── Interaction handlers ──────────────────────────────────────────────────

  const handleWheel = useCallback((e: React.WheelEvent) => {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.12 : 0.9;
    setTransform((t) => ({ ...t, scale: Math.min(4, Math.max(0.2, t.scale * factor)) }));
  }, []);

  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    if (e.button !== 0) return;
    setIsPanning(true);
    setPanStart({ x: e.clientX - transform.x, y: e.clientY - transform.y });
  }, [transform]);

  const handleMouseMove = useCallback((e: React.MouseEvent) => {
    if (!isPanning) return;
    setTransform((t) => ({ ...t, x: e.clientX - panStart.x, y: e.clientY - panStart.y }));
  }, [isPanning, panStart]);

  const handleMouseUp = useCallback(() => setIsPanning(false), []);

  const handleNodeClick = useCallback((node: GraphNode, e: React.MouseEvent) => {
    e.stopPropagation();
    setSelectedNode((prev) => (prev?.id === node.id ? null : node));
    onNodeClick?.(node);
  }, [onNodeClick]);

  const handleKeyDown = useCallback((e: React.KeyboardEvent, node: GraphNode) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      setSelectedNode((prev) => (prev?.id === node.id ? null : node));
      onNodeClick?.(node);
    }
  }, [onNodeClick]);

  const resetView = () => setTransform({ x: 0, y: 0, scale: 1 });
  const zoomIn = () => setTransform((t) => ({ ...t, scale: Math.min(4, t.scale * 1.2) }));
  const zoomOut = () => setTransform((t) => ({ ...t, scale: Math.max(0.2, t.scale * 0.85) }));

  // ── Minimap ───────────────────────────────────────────────────────────────

  const minimapScale = 0.1;
  const minimapW = 120;
  const minimapH = 80;

  return (
    <div className={cn("relative w-full h-full rounded-[var(--radius-lg)] overflow-hidden border border-[var(--color-border)] bg-[var(--color-surface-0)]", className)}>
      {/* Controls */}
      <div className="absolute top-3 left-3 z-20 flex flex-col gap-1.5" role="toolbar" aria-label="Graph controls">
        <Button variant="secondary" size="icon-sm" onClick={zoomIn} aria-label="Zoom in" title="Zoom in">
          <ZoomIn size={14} />
        </Button>
        <Button variant="secondary" size="icon-sm" onClick={zoomOut} aria-label="Zoom out" title="Zoom out">
          <ZoomOut size={14} />
        </Button>
        <Button variant="secondary" size="icon-sm" onClick={resetView} aria-label="Reset view" title="Reset view">
          <RotateCcw size={12} />
        </Button>
        <Button
          variant="secondary"
          size="icon-sm"
          onClick={() => setShowMinimap((v) => !v)}
          aria-label="Toggle minimap"
          aria-pressed={showMinimap}
          title="Toggle minimap"
        >
          <Map size={12} />
        </Button>
      </div>

      {/* Legend */}
      <div className="absolute top-3 right-3 z-20 rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-1)]/90 px-2.5 py-2 space-y-2 glass" role="legend" aria-label="Graph legend">
        <div className="text-[9px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)]">Nodes</div>
        {LEGEND_ITEMS.map((item) => (
          <div key={item.type} className="flex items-center gap-1.5 text-[10px]">
            <span className="h-2 w-2 rounded-full shrink-0" style={{ backgroundColor: NODE_COLORS[item.type] }} />
            <span className="text-[var(--color-text-secondary)]">{item.label}</span>
          </div>
        ))}
        <div className="pt-1 border-t border-[var(--color-border-subtle)]">
          <div className="text-[9px] font-semibold uppercase tracking-wider text-[var(--color-text-tertiary)] mb-1.5">Edges</div>
          {EDGE_LEGEND.map((item) => (
            <div key={item.type} className="flex items-center gap-1.5 text-[10px] mb-1">
              <span className="h-0.5 w-4 shrink-0 rounded-full" style={{ backgroundColor: EDGE_COLORS[item.type] }} />
              <span className="text-[var(--color-text-secondary)]">{item.label}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Selected node info */}
      <AnimatePresence>
        {selectedNode && (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 8 }}
            className="absolute bottom-3 left-3 z-20 rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-2)] px-3 py-2 max-w-[280px] glass"
            role="status"
            aria-live="polite"
          >
            <div className="text-[9px] uppercase tracking-wider text-[var(--color-text-tertiary)] mb-0.5 capitalize">
              {selectedNode.type.replace("_", " ")}
            </div>
            <div className="text-[11px] font-semibold text-[var(--color-text-primary)] leading-snug">
              {selectedNode.label}
            </div>
            {selectedNode.confidence !== undefined && (
              <div className="text-[10px] text-[var(--color-brand-300)] mt-0.5">
                Confidence: {(selectedNode.confidence * 100).toFixed(0)}%
              </div>
            )}
            <div className="text-[9px] text-[var(--color-text-tertiary)] mt-1">
              {neighbors.size - 1} connected nodes
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Minimap */}
      <AnimatePresence>
        {showMinimap && (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            className="absolute bottom-3 right-3 z-20 rounded-[var(--radius-md)] border border-[var(--color-border)] bg-[var(--color-surface-1)]/80 overflow-hidden glass"
            style={{ width: minimapW, height: minimapH }}
            aria-label="Graph minimap"
            role="img"
          >
            <svg width={minimapW} height={minimapH}>
              {data.edges.map((edge) => {
                const src = data.nodes.find((n) => n.id === edge.source);
                const tgt = data.nodes.find((n) => n.id === edge.target);
                if (!src?.x || !src?.y || !tgt?.x || !tgt?.y) return null;
                return (
                  <line
                    key={edge.id}
                    x1={src.x * minimapScale}
                    y1={src.y * minimapScale}
                    x2={tgt.x * minimapScale}
                    y2={tgt.y * minimapScale}
                    stroke={EDGE_COLORS[edge.type]}
                    strokeOpacity={0.4}
                    strokeWidth={0.5}
                  />
                );
              })}
              {data.nodes.map((node) => (
                <circle
                  key={node.id}
                  cx={(node.x ?? 400) * minimapScale}
                  cy={(node.y ?? 320) * minimapScale}
                  r={Math.max(1.5, (node.radius ?? 10) * minimapScale)}
                  fill={NODE_COLORS[node.type]}
                  opacity={selectedNode ? (neighbors.has(node.id) || node.id === selectedNode.id ? 1 : 0.3) : 0.7}
                />
              ))}
              {/* Viewport indicator */}
              <rect
                x={Math.max(0, -transform.x * minimapScale)}
                y={Math.max(0, -transform.y * minimapScale)}
                width={Math.min(minimapW, (800 / transform.scale) * minimapScale)}
                height={Math.min(minimapH, (600 / transform.scale) * minimapScale)}
                fill="none"
                stroke="var(--color-brand-400)"
                strokeWidth={0.8}
                strokeDasharray="2 1"
                rx={1}
              />
            </svg>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main SVG */}
      <svg
        ref={svgRef}
        width="100%"
        height="100%"
        style={{ cursor: isPanning ? "grabbing" : "grab", minHeight: 500 }}
        onWheel={handleWheel}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        onClick={() => setSelectedNode(null)}
        aria-label="Knowledge graph"
        role="img"
      >
        {/* Defs */}
        <defs>
          {Object.entries(EDGE_COLORS).map(([type, color]) => (
            <marker
              key={type}
              id={`arrow-${type}`}
              viewBox="0 0 8 8"
              refX="7"
              refY="4"
              markerWidth="6"
              markerHeight="6"
              orient="auto"
            >
              <path d="M0,0 L0,8 L8,4 Z" fill={color} opacity={0.7} />
            </marker>
          ))}
          <filter id="glow">
            <feGaussianBlur stdDeviation="2" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        </defs>

        <g transform={`translate(${transform.x},${transform.y}) scale(${transform.scale})`}>
          {/* Edges */}
          <g role="group" aria-label="Graph edges">
            {data.edges.map((edge) => {
              const src = data.nodes.find((n) => n.id === edge.source);
              const tgt = data.nodes.find((n) => n.id === edge.target);
              if (!src?.x || !src?.y || !tgt?.x || !tgt?.y) return null;

              const isHighlighted =
                !selectedNode ||
                (neighbors.has(edge.source) && neighbors.has(edge.target));

              // Shorten line to stop at node perimeter
              const dx = tgt.x - src.x;
              const dy = tgt.y - src.y;
              const dist = Math.sqrt(dx * dx + dy * dy);
              const srcR = src.radius ?? NODE_RADIUS[src.type] ?? 10;
              const tgtR = tgt.radius ?? NODE_RADIUS[tgt.type] ?? 10;
              const x1 = src.x + (dx / dist) * srcR;
              const y1 = src.y + (dy / dist) * srcR;
              const x2 = tgt.x - (dx / dist) * (tgtR + 4);
              const y2 = tgt.y - (dy / dist) * (tgtR + 4);

              return (
                <line
                  key={edge.id}
                  x1={x1} y1={y1} x2={x2} y2={y2}
                  stroke={EDGE_COLORS[edge.type]}
                  strokeWidth={isHighlighted ? 1.5 : 0.5}
                  strokeOpacity={isHighlighted ? 0.7 : 0.15}
                  markerEnd={`url(#arrow-${edge.type})`}
                  strokeDasharray={edge.type === "contradicts" ? "4 2" : undefined}
                  style={{ transition: "stroke-opacity 0.2s, stroke-width 0.2s" }}
                  aria-label={`${edge.type}: ${src.label} → ${tgt.label}`}
                />
              );
            })}
          </g>

          {/* Nodes */}
          <g role="group" aria-label="Graph nodes">
            {data.nodes.map((node) => {
              const r = node.radius ?? NODE_RADIUS[node.type] ?? 10;
              const color = node.color ?? NODE_COLORS[node.type];
              const isSelected = selectedNode?.id === node.id;
              const isNeighbor = neighbors.has(node.id);
              const isHighlighted = !selectedNode || isSelected || isNeighbor;
              const x = node.x ?? 400;
              const y = node.y ?? 320;

              return (
                <g
                  key={node.id}
                  transform={`translate(${x},${y})`}
                  role="button"
                  tabIndex={0}
                  aria-label={`${node.type}: ${node.label}${node.confidence !== undefined ? `, confidence ${(node.confidence * 100).toFixed(0)}%` : ""}`}
                  aria-pressed={isSelected}
                  onClick={(e) => handleNodeClick(node, e)}
                  onKeyDown={(e) => handleKeyDown(e, node)}
                  onMouseEnter={(e) => {
                    setHoveredNode(node);
                    const svgRect = svgRef.current?.getBoundingClientRect();
                    if (svgRect) {
                      setHoveredPos({
                        x: (x * transform.scale + transform.x),
                        y: (y * transform.scale + transform.y),
                      });
                    }
                  }}
                  onMouseLeave={() => setHoveredNode(null)}
                  style={{ cursor: "pointer", transition: "opacity 0.2s" }}
                  opacity={isHighlighted ? 1 : 0.2}
                >
                  {/* Glow ring for selected */}
                  {isSelected && (
                    <circle
                      r={r + 6}
                      fill="none"
                      stroke={color}
                      strokeWidth={2}
                      strokeOpacity={0.4}
                      filter="url(#glow)"
                    />
                  )}

                  {/* Confidence arc for knowledge nodes */}
                  {node.confidence !== undefined && node.type === "knowledge" && (
                    <>
                      {/* Background arc */}
                      <circle r={r + 3} fill="none" stroke="var(--color-border)" strokeWidth={2} />
                      {/* Progress arc */}
                      <circle
                        r={r + 3}
                        fill="none"
                        stroke={color}
                        strokeWidth={2}
                        strokeDasharray={`${(node.confidence * 2 * Math.PI * (r + 3)).toFixed(1)} 999`}
                        strokeLinecap="round"
                        transform="rotate(-90)"
                        opacity={0.8}
                      />
                    </>
                  )}

                  {/* Main node circle */}
                  <circle
                    r={r}
                    fill={color}
                    fillOpacity={isSelected ? 0.9 : 0.75}
                    stroke={isSelected ? color : "var(--color-border)"}
                    strokeWidth={isSelected ? 2 : 1}
                    style={{ transition: "fill-opacity 0.15s, r 0.15s" }}
                  />

                  {/* Node label */}
                  <text
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fontSize={r > 14 ? 7 : 6}
                    fill="white"
                    fontWeight="600"
                    style={{ pointerEvents: "none", userSelect: "none" }}
                    aria-hidden
                  >
                    {node.type === "research_program"
                      ? node.id.slice(0, 6)
                      : node.label.slice(0, r > 14 ? 4 : 2)}
                  </text>

                  {/* Hover label below */}
                  {(hoveredNode?.id === node.id || isSelected) && (
                    <text
                      y={r + 10}
                      textAnchor="middle"
                      fontSize={9}
                      fill="var(--color-text-secondary)"
                      fontWeight="500"
                      style={{ pointerEvents: "none", userSelect: "none" }}
                      aria-hidden
                    >
                      {node.label.slice(0, 20)}{node.label.length > 20 ? "…" : ""}
                    </text>
                  )}
                </g>
              );
            })}
          </g>

          {/* Tooltip */}
          {hoveredNode && hoveredNode.x !== undefined && hoveredNode.y !== undefined && (
            <NodeTooltip node={hoveredNode} x={hoveredNode.x} y={hoveredNode.y} />
          )}
        </g>
      </svg>

      {/* Keyboard hint */}
      <div className="absolute bottom-3 left-1/2 -translate-x-1/2 text-[9px] text-[var(--color-text-disabled)] pointer-events-none">
        Scroll to zoom · Drag to pan · Click node to highlight neighbors · Tab to navigate
      </div>
    </div>
  );
}
