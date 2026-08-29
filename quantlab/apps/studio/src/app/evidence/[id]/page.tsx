"use client";

import { use, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { ArrowLeft, GitCompare, Network, TrendingUp } from "lucide-react";
import { Button } from "@/components/design-system/Button";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/design-system/Card";
import { Skeleton } from "@/components/design-system/Skeleton";
import { ErrorState } from "@/components/design-system/EmptyState";
import { EvidenceMetadataPanel } from "@/components/evidence/EvidenceMetadataPanel";
import { ConfidenceTrendChart } from "@/components/evidence/ConfidenceChart";
import { RelationshipGraph } from "@/components/evidence/RelationshipGraph";
import { VersionHistory } from "@/components/evidence/VersionHistory";
import { evidenceExplorerService } from "@/lib/mock/services.evidence";

interface EvidenceDetailPageProps {
  params: Promise<{ id: string }>;
}

export default function EvidenceDetailPage({ params }: EvidenceDetailPageProps) {
  const { id } = use(params);
  const router = useRouter();
  const [compareId, setCompareId] = useState<string | null>(null);

  const { data: evidence, isLoading, error } = useQuery({
    queryKey: ["evidence-detail", id],
    queryFn: () => evidenceExplorerService.getById(id),
  });

  const { data: graphData, isLoading: graphLoading } = useQuery({
    queryKey: ["evidence-graph-node", id],
    queryFn: () => evidenceExplorerService.getGraphData([id]),
    enabled: !!evidence,
  });

  if (isLoading) {
    return (
      <div className="p-6 space-y-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Skeleton key={i} className="h-16 rounded-xl" />
        ))}
      </div>
    );
  }

  if (error || !evidence) {
    return <ErrorState message="Evidence record not found" onRetry={() => router.back()} />;
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="p-6 space-y-6 max-w-[1400px] mx-auto"
    >
      {/* Breadcrumb */}
      <div className="flex items-center gap-3">
        <Button variant="ghost" size="sm" onClick={() => router.back()}>
          <ArrowLeft size={14} /> Evidence
        </Button>
        <span className="text-[var(--color-text-disabled)]">/</span>
        <span className="text-sm font-mono text-[var(--color-text-tertiary)]">{evidence.id}</span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main metadata */}
        <div className="lg:col-span-2 space-y-6">
          <Card padding="none" className="overflow-hidden">
            <EvidenceMetadataPanel
              evidence={evidence}
              mode="page"
              onCompare={(cid) => {
                setCompareId(cid);
                router.push(`/evidence/compare?ids=${cid}`);
              }}
            />
          </Card>
        </div>

        {/* Right sidebar */}
        <div className="space-y-4">
          {/* Confidence trend */}
          <Card padding="md">
            <CardHeader>
              <CardTitle className="flex items-center gap-1.5">
                <TrendingUp size={13} className="text-[var(--color-brand-400)]" />
                Confidence History
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ConfidenceTrendChart data={evidence.confidenceHistory} height={160} />
            </CardContent>
          </Card>

          {/* Version history */}
          <Card padding="md">
            <CardHeader>
              <CardTitle>Version History</CardTitle>
            </CardHeader>
            <CardContent>
              <VersionHistory versions={evidence.versions} />
            </CardContent>
          </Card>

          {/* Relationships */}
          <Card padding="md">
            <CardHeader>
              <CardTitle className="flex items-center gap-1.5">
                <Network size={13} className="text-[var(--color-brand-400)]" />
                Relationships
              </CardTitle>
              <Button
                variant="ghost"
                size="xs"
                onClick={() => router.push(`/evidence/relationships?focus=${id}`)}
              >
                Expand
              </Button>
            </CardHeader>
            <CardContent>
              {graphLoading ? (
                <Skeleton className="h-48 rounded-lg" />
              ) : (
                <RelationshipGraph
                  nodes={graphData?.nodes ?? []}
                  edges={graphData?.edges ?? []}
                  selectedId={id}
                  onSelectNode={(nodeId) => {
                    if (nodeId !== id) router.push(`/evidence/${nodeId}`);
                  }}
                  height={280}
                />
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </motion.div>
  );
}
