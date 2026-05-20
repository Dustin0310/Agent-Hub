import api from "./index";

export interface LlmApiKey {
  id: number;
  name: string;
  provider: string;
  api_key: string;
  base_url: string;
  model_name: string;
  key_type: string; // chat | embedding
  is_active: boolean;
  created_at: string;
}

export interface CreateApiKeyRequest {
  name: string;
  provider: string;
  api_key: string;
  base_url?: string;
  model_name: string;
  key_type?: string; // chat | embedding
}

export const apiKeyApi = {
  list: (keyType?: string) =>
    api.get<LlmApiKey[]>("/api-keys", { params: keyType ? { key_type: keyType } : {} }),
  create: (data: CreateApiKeyRequest) => api.post<LlmApiKey>("/api-keys", data),
  update: (id: number, data: Partial<CreateApiKeyRequest>) =>
    api.put<LlmApiKey>(`/api-keys/${id}`, data),
  delete: (id: number) => api.delete(`/api-keys/${id}`),
  test: (id: number) => api.post<{ ok: boolean; message: string; detail?: string; response_preview?: string }>(`/api-keys/${id}/test`),
};
