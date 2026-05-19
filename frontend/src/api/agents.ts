import api from "./index";
import type { SkillItem, ToolItem } from "./agentTemplates";

export interface Agent {
  id: number;
  name: string;
  template_id: number;
  template?: {
    id: number;
    name: string;
    domain: string;
  };
  custom_prompt: string;
  enabled_skills: string[];
  enabled_tools: string[];
  api_key_id: number;
  api_key?: {
    id: number;
    name: string;
    provider: string;
  };
  knowledge_base_ids: number[];
  database_ids: number[];
  business_knowledge_ids: number[];
  semantic_model_ids: number[];
  config: Record<string, unknown>;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateAgentRequest {
  name: string;
  template_id: number;
  custom_prompt?: string;
  enabled_skills?: string[];
  enabled_tools?: string[];
  api_key_id: number;
  knowledge_base_ids?: number[];
  database_ids?: number[];
  business_knowledge_ids?: number[];
  semantic_model_ids?: number[];
  config?: Record<string, unknown>;
}

export const agentApi = {
  list: () => api.get<Agent[]>("/agents"),
  get: (id: number) => api.get<Agent>(`/agents/${id}`),
  create: (data: CreateAgentRequest) => api.post<Agent>("/agents", data),
  update: (id: number, data: Partial<CreateAgentRequest>) =>
    api.put<Agent>(`/agents/${id}`, data),
  delete: (id: number) => api.delete(`/agents/${id}`),
};
