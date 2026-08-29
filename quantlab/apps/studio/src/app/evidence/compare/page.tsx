"use client";

import { Suspense, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowLeft, GitCompare, Plus, X } from "lucide-react";
import { Button } from "@/components/design-system/Button";
import { Card } from "@/components/design-system/Card";
import { Skeleton } from "@/components/design-system/Skeleton";
import { EvidenceDiffViewer } from "@/components/evidence/EvidenceDiffViewer";
import { evidenceExplorerService } from "@/lib/mock/services.evidence";
import { cn } from "@/lib/utils";

function CompareContent() {
  const router = useRouter();
  const params = useSearchParams();
  const idsParam = params.get("ids") ?? "";
  const initialIds = idsParam.split(",").filter(Boolean).slice(0, 4);
  const [ids, setIds] = useState<string[]>(initialIds);
  const [showAll, setShowAll] = useState(false);
  const [pivot, setPivot] = useState(0); // Index of left pivot for pairwise comparison

  const { data: evidenceList, isLoading } = useQuery({
    queryKey: ["evidence-compare", ids],
    queryFn: () => evidenceExplorerService.getByIds(ids),
    enabled: ids.length > 0,
  });

  function removeId(id: string) {
    setIds((prev) => prev.filter((i) => i !== id));
    if (pivot >= ids.length - 1) setPivot(Math.max(0, pivot - 1));
  }

  const left = evidenceList?.[pivot];
  const comparisons = evidenceList?.filter((_, i) => i !== pivot) ?? [];

  return (
    <div className="p-6 space-y-6 max-w-[1400px] mx-auto">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="sm" onClick={() => router.back()}>
          <ArrowLeft size={14} />
          Back
        </Button>
        <div className="flex-1">
          <h1 className="text-xl font-bold text-[var(--color-text-primary)] flex items-center gap-2">
            <GitCompare size={20} className="text-[var(--color-brand-400)]" />
            Evidence Comparison
          </h1>
          <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5">
            Comparing {ids.length} evidence records — {evidenceList?.filter(e=>e).length ?? 0} loaded
          </p>
        </div>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => setShowAll(!showAll)}
        >
          {showAll ? "Show changes only" : "Show all fields"}
        </Button>
      </div>

      {/* Loaded IDs strip */}
      <div className="flex items-center gap-2 flex-wrap">
        <span className="text-xs text-[var(--color-text-disabled)]">Comparing:</span>
        {ids.map((id, i) => (
          <button
            key={id}
            onClick={() => setPivot(i)}
            className={cn(
              "flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-mono border transition-all",
              i === pivot
                ? "bg-[var(--color-brand-500)]/20 border-[var(--color-brand-500)]/40 text-[var(--color-brand-300)]"
                : "border-[var(--color-border)] text-[var(--color-text-secondary)] hover:border-[var(--color-brand-400)]"
            )}
          >
            {id}
            <span onClick={(e) => { e.stopPropagation(); removeId(id); }} className="text-[var(--color-text-disabled)] hover:text-[var(--color-error)] ml-0.5">
              <X size={10} />
            </span>
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {Array.from({ length: 2 }).map((_, i) => (
            <Card key={i} padding="lg">
              {Array.from({ length: 8 }).map((_, j) => (
                <Skeleton key={j} className="h-8 mb-2 rounded" />
              ))}
            </Card>
          ))}
        </div>
      ) : !left ? (
        <div className="py-16 text-center text-sm text-[var(--color-text-disabled)]">
          No valid evidence records found for the given IDs
        </div>
      ) : (
        <div className="space-y-8">
          {comparisons.length === 0 ? (
            <div className="py-16 text-center space-y-2">
              <GitCompare size={32} className="mx-auto text-[var(--color-text-disabled)]" />
              <p className="text-sm text-[var(--color-text-disabled)]">Add at least 2 evidence records to compare</p>
              <Button variant="secondary" size="sm" onClick={() => router.push("/evidence")}>
                <Plus size={13} /> Add Evidence
              </Button>
            </div>
          ) : (
            comparisons.map((right, i) => (
              <motion.div
                key={right.id}
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.08 }}
              >
                <Card padding="lg">
                  <EvidenceDiffViewer
                    left={left}
                    right={right}
                    showAllRows={showAll}
                  />
                </Card>
              </motion.div>
            ))
          )}
        </div>
      )}
    </div>
  );
}

export default function ComparePage() {
  return (
    <Suspense fallback={
      <div className="p-6 space-y-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Skeleton key={i} className="h-12 rounded-xl" />
        ))}
      </div>
    }>
      <CompareContent />
    </Suspense>
  );
}
