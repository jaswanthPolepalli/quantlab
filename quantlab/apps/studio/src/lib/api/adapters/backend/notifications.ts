/**
 * Backend Adapter – Notifications
 *
 * Expected Python API contract:
 *   GET /api/v1/notifications
 */

import type { NotificationsAdapter } from "../types";
import { getApiClient } from "../../client";
import type { Notification } from "@/types";

export const notificationsBackendAdapter: NotificationsAdapter = {
  async getAll(): Promise<Notification[]> {
    const res = await getApiClient().get<Notification[]>("/api/v1/notifications");
    return res.data;
  },
};
