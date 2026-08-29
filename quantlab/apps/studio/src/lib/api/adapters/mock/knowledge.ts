import type { KnowledgeAdapter } from "../types";
import { knowledgeService } from "@/lib/mock/services";

export const knowledgeAdapter: KnowledgeAdapter = {
  list: (page, pageSize) => knowledgeService.list(page, pageSize),
  getById: (id) => knowledgeService.getById(id),
};
