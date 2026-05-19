import api from "./index";

export interface AgentTemplate {
  id: number;
  name: string;
  domain: string;
  description: string;
  execution_pattern: "react" | "planner_executor" | "multi_agent";
  preset_system_prompt: string;
  available_skills: SkillItem[];
  available_tools: ToolItem[];
  icon: string;
  is_active: boolean;
  created_at: string;
}

export interface SkillItem {
  id: string;
  name: string;
  description: string;
}

export interface ToolItem {
  id: string;
  name: string;
  description: string;
}

export const agentTemplateApi = {
  list: () => api.get<AgentTemplate[]>("/agent-templates"),
  get: (id: number) => api.get<AgentTemplate>(`/agent-templates/${id}`),
};
