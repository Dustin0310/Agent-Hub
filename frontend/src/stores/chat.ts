import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { chatApi, type Conversation, type Message } from "@/api/chat";

export const useChatStore = defineStore("chat", () => {
  const conversations = ref<Conversation[]>([]);
  const messages = ref<Message[]>([]);
  const loading = ref(false);
  const streaming = ref(false);
  const streamingContent = ref("");
  const streamingError = ref<string | null>(null);

  /** The currently displayed assistant message during streaming */
  const streamingMessage = computed<Message | null>(() => {
    if (!streaming.value || !streamingContent.value) return null;
    return {
      id: -1,
      conversation_id: 0,
      role: "assistant",
      content: streamingContent.value,
      created_at: new Date().toISOString(),
    };
  });

  async function fetchConversations(agentId: number) {
    const { data } = await chatApi.getConversations(agentId);
    conversations.value = data;
  }

  async function createConversation(agentId: number) {
    const { data } = await chatApi.createConversation(agentId);
    conversations.value.unshift(data);
    return data;
  }

  async function deleteConversation(id: number) {
    await chatApi.deleteConversation(id);
    conversations.value = conversations.value.filter((c) => c.id !== id);
  }

  async function fetchMessages(conversationId: number) {
    loading.value = true;
    try {
      const { data } = await chatApi.getMessages(conversationId);
      messages.value = data;
    } finally {
      loading.value = false;
    }
  }

  /**
   * Send a message using SSE streaming.
   * The assistant response is streamed chunk-by-chunk via streamingContent.
   * On completion, the full response is appended to messages.
   */
  async function sendMessage(conversationId: number, content: string) {
    // Add user message immediately
    messages.value.push({
      id: Date.now(),
      conversation_id: conversationId,
      role: "user",
      content,
      created_at: new Date().toISOString(),
    });

    // Reset streaming state
    streaming.value = true;
    streamingContent.value = "";
    streamingError.value = null;

    const url = `/api/conversations/${conversationId}/messages`;
    const body = { content };

    try {
      const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const reader = response.body?.getReader();
      if (!reader) throw new Error("No response stream");

      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        // Keep the last potentially incomplete line in the buffer
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const data = line.slice(6).trim();
          if (data === "[DONE]") continue;

          try {
            const parsed = JSON.parse(data);
            if (parsed.error) {
              streamingError.value = parsed.error;
            } else if (parsed.content) {
              streamingContent.value += parsed.content;
            }
          } catch {
            // Non-JSON data, treat as plain text content
            if (data) streamingContent.value += data;
          }
        }
      }

      // Stream finished — save the full assistant message
      if (streamingContent.value) {
        messages.value.push({
          id: Date.now() + 1,
          conversation_id: conversationId,
          role: "assistant",
          content: streamingContent.value,
          created_at: new Date().toISOString(),
        });
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : String(err);
      if (msg !== "AbortError") {
        streamingError.value = msg;
      }
    } finally {
      streaming.value = false;
      streamingContent.value = "";
    }
  }

  return {
    conversations,
    messages,
    loading,
    streaming,
    streamingContent,
    streamingError,
    streamingMessage,
    fetchConversations,
    createConversation,
    deleteConversation,
    fetchMessages,
    sendMessage,
  };
});
