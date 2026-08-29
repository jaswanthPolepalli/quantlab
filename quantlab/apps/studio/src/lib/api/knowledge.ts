/**
 * Domain API – Knowledge
 */
import { knowledgeAdapter } from "./adapters";
import { normaliseError } from "./errors";
import type { Knowledge, PaginatedResponse } from "@/types";

export async function listKnowledge(page = 1, pageSize = 20): Promise<PaginatedResponse<Knowledge>> {
  const adapter = await knowledgeAdapter();
  return adapter.list(page, pageSize).catch((e) => { throw normaliseError(e, "knowledge.list"); });
}

export async function getKnowledgeById(id: string): Promise<Knowledge | null> {
  const adapter = await knowledgeAdapter();
  return adapter.getById(id).catch((e) => { throw normaliseError(e, "knowledge.getById"); });
}
