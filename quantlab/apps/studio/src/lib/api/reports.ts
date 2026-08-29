/**
 * Domain API – Reports
 */
import { reportsAdapter } from "./adapters";
import { normaliseError } from "./errors";
import type { Report, PaginatedResponse } from "@/types";

export async function listReports(page = 1, pageSize = 20): Promise<PaginatedResponse<Report>> {
  const adapter = await reportsAdapter();
  return adapter.list(page, pageSize).catch((e) => { throw normaliseError(e, "reports.list"); });
}

export async function getReportById(id: string): Promise<Report | null> {
  const adapter = await reportsAdapter();
  return adapter.getById(id).catch((e) => { throw normaliseError(e, "reports.getById"); });
}
