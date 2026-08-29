"use client";

import { useQuery } from "@tanstack/react-query";
import { Card, CardHeader, CardTitle, CardContent, Skeleton } from "@/components/design-system";
import { Timeline } from "@/components/design-system/Timeline";
import { activityService } from "@/lib/mock/services";

export function RecentActivity() {
  const { data, isLoading } = useQuery({
    queryKey: ["recent-activity"],
    queryFn: () => activityService.getRecent(8),
  });

  return (
    <Card padding="none">
      <div className="p-4">
        <CardHeader className="border-none pb-0">
          <CardTitle>Recent Activity</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="space-y-4 pt-2">
              {Array.from({ length: 4 }).map((_, i) => (
                <div key={i} className="flex gap-3">
                  <Skeleton className="h-10 w-10 rounded-full shrink-0" />
                  <div className="flex-1 space-y-1.5 pt-1">
                    <Skeleton className="h-3 w-3/4" />
                    <Skeleton className="h-2.5 w-1/2" />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <Timeline items={data ?? []} className="pt-2" />
          )}
        </CardContent>
      </div>
    </Card>
  );
}
