import type { NotificationsAdapter } from "../types";
import { notificationService } from "@/lib/mock/services";

export const notificationsAdapter: NotificationsAdapter = {
  getAll: () => notificationService.getAll(),
};
