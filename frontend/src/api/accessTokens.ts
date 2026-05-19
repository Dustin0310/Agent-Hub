import api from "./index";

export interface AccessToken {
  id: number;
  name: string;
  token?: string | null;
  token_prefix: string;
  permissions: string;
  is_active: boolean;
  expires_at: string | null;
  last_used_at: string | null;
  created_at: string;
}

export interface CreateAccessTokenRequest {
  name: string;
  permissions: string;
}

export const accessTokenApi = {
  list: () => api.get<AccessToken[]>("/access-tokens"),
  create: (data: CreateAccessTokenRequest) => api.post<AccessToken>("/access-tokens", data),
  delete: (id: number) => api.delete(`/access-tokens/${id}`),
  revoke: (id: number) => api.put(`/access-tokens/${id}/revoke`),
};
