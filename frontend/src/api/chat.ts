import api from "./index";

export interface Conversation {
  id: number;
  agent_id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: number;
  conversation_id: number;
  role: "user" | "assistant" | "tool";
  content: string;
  tool_calls?: ToolCall[];
  metadata?: Record<string, unknown>;
  created_at: string;
}

export interface ToolCall {
  id: string;
  name: string;
  arguments: string;
  result?: string;
}

export const chatApi = {
  getConversations: (agentId: number) =>
    api.get<Conversation[]>(`/agents/${agentId}/conversations`),
  createConversation: (agentId: number) =>
    api.post<Conversation>(`/agents/${agentId}/conversations`),
  deleteConversation: (conversationId: number) =>
    api.delete(`/conversations/${conversationId}`),
  getMessages: (conversationId: number) =>
    api.get<Message[]>(`/conversations/${conversationId}/messages`),
  sendMessage: (conversationId: number, content: string) =>
    api.post(`/conversations/${conversationId}/messages`, { content }),
};
