import api from "./index";

export interface Stats {
  agent_count: number;
  template_count: number;
  api_key_count: number;
  conversation_count: number;
}

export const statsApi = {
  getStats: () => api.get<Stats>("/stats"),
};
