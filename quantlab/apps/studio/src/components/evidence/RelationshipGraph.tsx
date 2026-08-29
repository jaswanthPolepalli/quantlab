"use client";

import { useRef, useEffect, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ZoomIn, ZoomOut, Maximize2, Info } from "lucide-react";
import { Button } from "@/components/design-system/Button";
import { Badge } from "@/components/design-system/Badge";
import { cn } from "@/lib/utils";
import type { GraphNode, GraphEdge, RelationshipKind } from "@/types/evidence";

// ── Constants ─────────────────────────────────────────────────────────────────

const NODE_RADIUS = 24;
const CANVAS_PADDING = 60;

const TYPE_COLORS: Record<string, string> = {
  statistical: "#62a0ea",
  quantitative: "#77c4f7",
  computational: "#57d389",
  observational: "#f8e45c",
  qualitative: "#dc8add",
};

const VALIDATION_BORDER: Record<string, string> = {
  passed: "#57d389",
  conditionally_passed: "#f8e45c",
  in_review: "#62a0ea",
  pending: "#888",
  failed: "#e05252",
};

const EDGE_COLORS: Record<RelationshipKind, string> = {
  supports: "#57d389",
  contradicts: "#e05252",
  extends: "#77c4f7",
  duplicates: "#f8e45c",
  derived_from: "#dc8add",
};

// ── Force layout (simple spring) ──────────────────────────────────────────────

function forceLayout(
  nodes: GraphNode[],
  edges: GraphEdge[],
  width: number,
  height: number,
  iterations = 80
): GraphNode[] {
  const pos = nodes.map((n, i) => ({
    ...n,
    x: n.x ?? CANVAS_PADDING + (Math.random() * (width - CANVAS_PADDING * 2)),
    y: n.y ?? CANVAS_PADDING + (Math.random() * (height - CANVAS_PADDING * 2)),
    vx: 0,
    vy: 0,
  }));

  const k = Math.sqrt((width * height) / (nodes.length || 1));
  const ideal = k * 1.5;

  for (let iter = 0; iter < iterations; iter++) {
    const cooling = 1 - iter / iterations;

    // Repulsion
    for (let i = 0; i < pos.length; i++) {
      for (let j = i + 1; j < pos.length; j++) {
        const dx = (pos[i]!.x ?? 0) - (pos[j]!.x ?? 0);
        const dy = (pos[i]!.y ?? 0) - (pos[j]!.y ?? 0);
        const dist = Math.max(Math.sqrt(dx * dx + dy * dy), 1);
        const force = (k * k) / dist;
        pos[i]!.vx += (dx / dist) * force;
        pos[i]!.vy += (dy / dist) * force;
        pos[j]!.vx -= (dx / dist) * force;
        pos[j]!.vy -= (dy / dist) * force;
      }
    }

    // Attraction
    for (const edge of edges) {
      const s = pos.find((n) => n.id === edge.source);
      const t = pos.find((n) => n.id === edge.target);
      if (!s || !t) continue;
      const dx = (s.x ?? 0) - (t.x ?? 0);
      const dy = (s.y ?? 0) - (t.y ?? 0);
      const dist = Math.max(Math.sqrt(dx * dx + dy * dy), 1);
      const force = (dist * dist) / ideal;
      s.vx -= (dx / dist) * force;
      s.vy -= (dy / dist) * force;
      t.vx += (dx / dist) * force;
      t.vy += (dy / dist) * force;
    }

    // Apply + clamp
    for (const n of pos) {
      const temp = cooling * 15;
      n.x = Math.min(width - CANVAS_PADDING, Math.max(CANVAS_PADDING, (n.x ?? 0) + Math.min(Math.max(n.vx, -temp), temp)));
      n.y = Math.min(height - CANVAS_PADDING, Math.max(CANVAS_PADDING, (n.y ?? 0) + Math.min(Math.max(n.vy, -temp), temp)));
      n.vx = 0;
      n.vy = 0;
    }
  }

  return pos as GraphNode[];
}

// ── RelationshipGraph ─────────────────────────────────────────────────────────

interface RelationshipGraphProps {
  nodes: GraphNode[];
  edges: GraphEdge[];
  selectedId?: string;
  onSelectNode?: (id: string) => void;
  className?: string;
  height?: number;
}

export function RelationshipGraph({
  nodes,
  edges,
  selectedId,
  onSelectNode,
  className,
  height = 480,
}: RelationshipGraphProps) {
  const svgRef = useRef<SVGSVGElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [layout, setLayout] = useState<GraphNode[]>([]);
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [dragging, setDragging] = useState<{ id: string; ox: number; oy: number } | null>(null);
  const [hoveredNode, setHoveredNode] = useState<string | null>(null);
  const [panStart, setPanStart] = useState<{ x: number; y: number; px: number; py: number } | null>(null);
  const [tooltip, setTooltip] = useState<{ node: GraphNode; x: number; y: number } | null>(null);

  const w = containerRef.current?.offsetWidth ?? 800;

  useEffect(() => {
    if (nodes.length === 0) return;
    const laid = forceLayout([...nodes], edges, w, height);
    setLayout(laid);
  }, [nodes.length, edges.length, w, height]);

  const getNodePos = (id: string) => layout.find((n) => n.id === id);

  function handleZoom(delta: number) {
    setZoom((z) => Math.min(3, Math.max(0.3, z + delta)));
  }

  function handleSvgMouseDown(e: React.MouseEvent<SVGSVGElement>) {
    if ((e.target as SVGElement).closest(".node-group")) return;
    setPanStart({ x: e.clientX, y: e.clientY, px: pan.x, py: pan.y });
  }

  function handleSvgMouseMove(e: React.MouseEvent<SVGSVGElement>) {
    if (panStart) {
      setPan({ x: panStart.px + (e.clientX - panStart.x), y: panStart.py + (e.clientY - panStart.y) });
    }
    if (dragging) {
      const rect = svgRef.current!.getBoundingClientRect();
      const x = (e.clientX - rect.left - pan.x) / zoom;
      const y = (e.clientY - rect.top - pan.y) / zoom;
      setLayout((prev) => prev.map((n) => n.id === dragging.id ? { ...n, x, y } : n));
    }
  }

  function handleSvgMouseUp() {
    setPanStart(null);
    setDragging(null);
  }

  function handleWheel(e: React.WheelEvent) {
    e.preventDefault();
    handleZoom(e.deltaY > 0 ? -0.1 : 0.1);
  }

  const isHighlighted = (nodeId: string) => {
    if (!hoveredNode && !selectedId) return true;
    const focused = hoveredNode ?? selectedId;
    if (!focused) return true;
    if (nodeId === focused) return true;
    return edges.some(
      (e) => (e.source === focused && e.target === nodeId) || (e.target === focused && e.source === nodeId)
    );
  };

  const edgeHighlighted = (edge: GraphEdge) => {
    if (!hoveredNode && !selectedId) return true;
    const focused = hoveredNode ?? selectedId;
    if (!focused) return true;
    return edge.source === focused || edge.target === focused;
  };

  return (
    <div ref={containerRef} className={cn("relative rounded-lg border border-[var(--color-border)] bg-[var(--color-surface-0)] overflow-hidden", className)} style={{ height }}>
      {/* Controls */}
      <div className="absolute top-3 right-3 z-10 flex flex-col gap-1">
        <Button variant="secondary" size="icon-sm" onClick={() => handleZoom(0.2)} aria-label="Zoom in"><ZoomIn size={13} /></Button>
        <Button variant="secondary" size="icon-sm" onClick={() => handleZoom(-0.2)} aria-label="Zoom out"><ZoomOut size={13} /></Button>
        <Button variant="secondary" size="icon-sm" onClick={() => { setZoom(1); setPan({ x: 0, y: 0 }); }} aria-label="Reset view"><Maximize2 size={13} /></Button>
      </div>

      {/* Legend */}
      <div className="absolute bottom-3 left-3 z-10 space-y-1">
        {(Object.entries(EDGE_COLORS) as [RelationshipKind, string][]).map(([kind, color]) => (
          <div key={kind} className="flex items-center gap-1.5">
            <div className="h-px w-5" style={{ backgroundColor: color, opacity: 0.8 }} />
            <span className="text-[9px] text-[var(--color-text-disabled)]">{kind}</span>
          </div>
        ))}
      </div>

      {/* SVG canvas */}
      <svg
        ref={svgRef}
        width="100%"
        height="100%"
        className="cursor-grab active:cursor-grabbing"
        onMouseDown={handleSvgMouseDown}
        onMouseMove={handleSvgMouseMove}
        onMouseUp={handleSvgMouseUp}
        onMouseLeave={handleSvgMouseUp}
        onWheel={handleWheel}
        aria-label="Evidence relationship graph"
        role="img"
      >
        <defs>
          {(Object.entries(EDGE_COLORS) as [RelationshipKind, string][]).map(([kind, color]) => (
            <marker
              key={kind}
              id={`arrow-${kind}`}
              viewBox="0 0 10 10"
              refX="9"
              refY="5"
              markerWidth="6"
              markerHeight="6"
              orient="auto"
            >
              <path d="M 0 0 L 10 5 L 0 10 z" fill={color} opacity={0.8} />
            </marker>
          ))}
        </defs>

        <g transform={`translate(${pan.x},${pan.y}) scale(${zoom})`}>
          {/* Edges */}
          {edges.map((edge) => {
            const s = getNodePos(edge.source);
            const t = getNodePos(edge.target);
            if (!s?.x || !s?.y || !t?.x || !t?.y) return null;
            const highlighted = edgeHighlighted(edge);

            // Arrow offset from node center to edge of circle
            const dx = t.x - s.x;
            const dy = t.y - s.y;
            const dist = Math.sqrt(dx * dx + dy * dy);
            const nx = dx / dist;
            const ny = dy / dist;

            return (
              <line
                key={edge.id}
                x1={s.x + nx * NODE_RADIUS}
                y1={s.y + ny * NODE_RADIUS}
                x2={t.x - nx * (NODE_RADIUS + 6)}
                y2={t.y - ny * (NODE_RADIUS + 6)}
                stroke={EDGE_COLORS[edge.kind]}
                strokeWidth={highlighted ? Math.max(1, edge.strength * 2.5) : 0.5}
                strokeOpacity={highlighted ? 0.85 : 0.15}
                markerEnd={highlighted ? `url(#arrow-${edge.kind})` : undefined}
                className="transition-all duration-200"
              />
            );
          })}

          {/* Nodes */}
          {layout.map((node) => {
            const highlighted = isHighlighted(node.id);
            const isSelected = node.id === selectedId;
            const fill = TYPE_COLORS[node.type] ?? "#888";
            const border = VALIDATION_BORDER[node.validationStatus] ?? "#888";

            return (
              <g
                key={node.id}
                className="node-group cursor-pointer"
                transform={`translate(${node.x ?? 0},${node.y ?? 0})`}
                onMouseDown={(e) => {
                  e.stopPropagation();
                  setDragging({ id: node.id, ox: node.x ?? 0, oy: node.y ?? 0 });
                }}
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectNode?.(node.id);
                }}
                onMouseEnter={(e) => {
                  setHoveredNode(node.id);
                  const rect = svgRef.current!.getBoundingClientRect();
                  setTooltip({ node, x: e.clientX - rect.left, y: e.clientY - rect.top });
                }}
                onMouseLeave={() => {
                  setHoveredNode(null);
                  setTooltip(null);
                }}
                role="button"
                aria-label={`Node: ${node.label}`}
                aria-pressed={isSelected}
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onSelectNode?.(node.id);
                  }
                }}
              >
                {/* Outer selection ring */}
                {isSelected && (
                  <circle r={NODE_RADIUS + 6} fill="none" stroke="var(--color-brand-400)" strokeWidth={2} strokeOpacity={0.6} />
                )}
                {/* Node circle */}
                <circle
                  r={NODE_RADIUS}
                  fill={fill}
                  fillOpacity={highlighted ? 0.9 : 0.2}
                  stroke={border}
                  strokeWidth={highlighted ? 2.5 : 1}
                  strokeOpacity={highlighted ? 1 : 0.3}
                  className="transition-all duration-200"
                />
                {/* Confidence fill */}
                <circle
                  r={NODE_RADIUS * node.confidence}
                  fill={fill}
                  fillOpacity={highlighted ? 0.3 : 0.05}
                />
                {/* Label */}
                <text
                  textAnchor="middle"
                  dy={NODE_RADIUS + 14}
                  fontSize={highlighted ? 9 : 8}
                  fill={highlighted ? "var(--color-text-primary)" : "var(--color-text-disabled)"}
                  className="pointer-events-none transition-all duration-200 select-none"
                  style={{ fontFamily: "var(--font-mono)" }}
                >
                  {node.id.replace("EVID-2026-", "")}
                </text>
              </g>
            );
          })}
        </g>
      </svg>

      {/* Tooltip */}
      <AnimatePresence>
        {tooltip && (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            transition={{ duration: 0.1 }}
            className="absolute z-20 pointer-events-none rounded-lg border border-[var(--color-border)] bg-[var(--color-surface-2)] shadow-[var(--shadow-panel)] p-2.5 max-w-xs"
            style={{
              left: Math.min(tooltip.x + 12, (containerRef.current?.offsetWidth ?? 800) - 200),
              top: Math.max(8, tooltip.y - 60),
            }}
          >
            <div className="text-[10px] font-mono text-[var(--color-text-disabled)] mb-1">{tooltip.node.id}</div>
            <div className="text-xs font-semibold text-[var(--color-text-primary)] mb-1.5 line-clamp-2">{tooltip.node.label}</div>
            <div className="flex items-center gap-1.5 flex-wrap">
              <Badge variant="outline" className="text-[9px] py-0">{tooltip.node.type}</Badge>
              <span className="text-[10px] text-[var(--color-text-secondary)]">
                {Math.round(tooltip.node.confidence * 100)}% confidence
              </span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Empty state */}
      {layout.length === 0 && (
        <div className="absolute inset-0 flex flex-col items-center justify-center gap-2 text-[var(--color-text-disabled)]">
          <Info size={24} />
          <span className="text-xs">No relationships to display</span>
        </div>
      )}
    </div>
  );
}
