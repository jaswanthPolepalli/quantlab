"use client";

import { useRef, useCallback } from "react";
import { motion } from "framer-motion";
import { Loader2 } from "lucide-react";
import { EvidenceCard } from "./EvidenceCard";
import type { RichEvidence } from "@/types/evidence";

interface EvidenceGridProps {
  evidence: RichEvidence[];
  compareIds?: Set<string>;
  selectedId?: string;
  onOpen?: (id: string) => void;
  onCompare?: (id: string) => void;
  onSelect?: (id: string) => void;
  hasMore?: boolean;
  isLoadingMore?: boolean;
  onLoadMore?: () => void;
  className?: string;
}

export function EvidenceGrid({
  evidence,
  compareIds = new Set(),
  selectedId,
  onOpen,
  onCompare,
  onSelect,
  hasMore = false,
  isLoadingMore = false,
  onLoadMore,
  className,
}: EvidenceGridProps) {
  const loaderRef = useRef<HTMLDivElement>(null);

  const observerRef = useCallback(
    (node: HTMLDivElement | null) => {
      if (!node || !hasMore) return;
      const observer = new IntersectionObserver(
        (entries) => {
          if (entries[0]?.isIntersecting && !isLoadingMore) {
            onLoadMore?.();
          }
        },
        { threshold: 0.5 }
      );
      observer.observe(node);
      return () => observer.disconnect();
    },
    [hasMore, isLoadingMore, onLoadMore]
  );

  return (
    <div className={className}>
      <motion.div
        layout
        className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4"
      >
        {evidence.map((ev, i) => (
          <EvidenceCard
            key={ev.id}
            evidence={ev}
            index={i}
            selected={ev.id === selectedId || compareIds.has(ev.id)}
            onOpen={onOpen}
            onCompare={onCompare}
            onSelect={onSelect}
          />
        ))}
      </motion.div>

      {/* Infinite scroll sentinel */}
      {(hasMore || isLoadingMore) && (
        <div
          ref={(node) => {
            loaderRef.current = node;
            observerRef(node);
          }}
          className="flex items-center justify-center py-8"
        >
          {isLoadingMore && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex items-center gap-2 text-xs text-[var(--color-text-disabled)]"
            >
              <Loader2 size={14} className="animate-spin" />
              Loading more evidence…
            </motion.div>
          )}
        </div>
      )}
    </div>
  );
}
