import api from "./index";

export interface KnowledgeBase {
  id: number;
  name: string;
  description: string | null;
  embedding_model: string;
  chunk_strategy: "fixed" | "sliding_window";
  chunk_size: number;
  chunk_overlap: number;
  retrieval_top_k: number;
  retrieval_score_threshold: number;
  vector_store_type: string | null;
  vector_store_config: Record<string, unknown> | null;
  api_key_id: number | null;
  embedding_key_id: number | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  document_count: number;
  total_chunks: number;
}

export interface KnowledgeBaseCreate {
  name: string;
  description?: string;
  embedding_model?: string;
  chunk_strategy?: "fixed" | "sliding_window";
  chunk_size?: number;
  chunk_overlap?: number;
  retrieval_top_k?: number;
  retrieval_score_threshold?: number;
  vector_store_type?: string;
  vector_store_config?: Record<string, unknown>;
  api_key_id?: number;
  embedding_key_id?: number;
}

export interface Document {
  id: number;
  knowledge_base_id: number;
  filename: string;
  file_type: string;
  file_size: number;
  chunk_count: number;
  status: "pending" | "processing" | "completed" | "failed";
  error_message: string | null;
  created_at: string;
}

export const knowledgeBaseApi = {
  list: () => api.get<KnowledgeBase[]>("/knowledge-bases"),
  get: (id: number) => api.get<KnowledgeBase>(`/knowledge-bases/${id}`),
  create: (data: KnowledgeBaseCreate) => api.post<KnowledgeBase>("/knowledge-bases", data),
  update: (id: number, data: Partial<KnowledgeBaseCreate> & { is_active?: boolean }) =>
    api.put<KnowledgeBase>(`/knowledge-bases/${id}`, data),
  delete: (id: number) => api.delete(`/knowledge-bases/${id}`),
  listDocuments: (kbId: number) => api.get<Document[]>(`/knowledge-bases/${kbId}/documents`),
  uploadDocument: (kbId: number, file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return api.post<Document>(`/knowledge-bases/${kbId}/documents`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  deleteDocument: (kbId: number, docId: number) =>
    api.delete(`/knowledge-bases/${kbId}/documents/${docId}`),
};
