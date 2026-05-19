import api from "./index";

export interface LlmApiKey {
  id: number;
  name: string;
  provider: string;
  api_key: string;
  base_url: string;
  model_name: string;
  is_active: boolean;
  created_at: string;
}

export interface CreateApiKeyRequest {
  name: string;
  provider: string;
  api_key: string;
  base_url?: string;
  model_name: string;
}

export const apiKeyApi = {
  list: () => api.get<LlmApiKey[]>("/api-keys"),
  create: (data: CreateApiKeyRequest) => api.post<LlmApiKey>("/api-keys", data),
  update: (id: number, data: Partial<CreateApiKeyRequest>) =>
    api.put<LlmApiKey>(`/api-keys/${id}`, data),
  delete: (id: number) => api.delete(`/api-keys/${id}`),
};
