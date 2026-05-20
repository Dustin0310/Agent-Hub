import api from "./index";

export interface DatabaseConfig {
  id: number;
  name: string;
  description: string | null;
  db_type: "mysql" | "postgresql" | "sqlite";
  host: string | null;
  port: number | null;
  database_name: string;
  username: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface DatabaseConfigCreate {
  name: string;
  description?: string;
  db_type: "mysql" | "postgresql" | "sqlite";
  host?: string;
  port?: number;
  database_name: string;
  username?: string;
  password?: string;
}

export interface ConnectionTestResult {
  success: boolean;
  message: string;
  db_type: string | null;
  database_name: string | null;
}

export const databaseApi = {
  list: () => api.get<DatabaseConfig[]>("/databases"),
  get: (id: number) => api.get<DatabaseConfig>(`/databases/${id}`),
  create: (data: DatabaseConfigCreate) => api.post<DatabaseConfig>("/databases", data),
  update: (id: number, data: Partial<DatabaseConfigCreate> & { is_active?: boolean }) =>
    api.put<DatabaseConfig>(`/databases/${id}`, data),
  delete: (id: number) => api.delete(`/databases/${id}`),
  testConnection: (id: number) => api.post<ConnectionTestResult>(`/databases/${id}/test`),
};
