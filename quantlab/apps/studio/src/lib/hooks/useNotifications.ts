/**
 * TanStack Query hook – Notifications
 */
"use client";

import { useQuery } from "@tanstack/react-query";
import { notificationsAdapter } from "@/lib/api/adapters";

async function getAllNotifications() {
  const adapter = await notificationsAdapter();
  return adapter.getAll();
}

export function useNotifications() {
  return useQuery({
    queryKey: ["notifications"],
    queryFn: getAllNotifications,
    staleTime: 30_000,
  });
}
