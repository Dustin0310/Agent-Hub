import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { chatApi, type Conversation, type Message } from "@/api/chat";

/** A single stage step displayed during streaming */
export interface StreamStep {
  type: "stage" | "tool_call" | "tool_result";
  label?: string;
  stage?: string;
  toolName?: string;
  toolArgs?: Record<string, unknown>;
  result?: string;
  timestamp: number;
}

export const useChatStore = defineStore("chat", () => {
  const conversations = ref<Conversation[]>([]);
  const messages = ref<Message[]>([]);
  const loading = ref(false);
  const streaming = ref(false);
  const streamingContent = ref("");
  const streamingError = ref<string | null>(null);
  /** Steps (stages / tool calls) shown during streaming */
  const streamSteps = ref<StreamStep[]>([]);

  /** AbortController for cancelling the current stream */
  let abortController: AbortController | null = null;
  /** Flag to signal stop from outside the read loop */
  let stopRequested = false;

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

  /** Current stage label for the thinking indicator */
  const currentStageLabel = computed(() => {
    if (!streaming.value) return "";
    // Find the last stage event
    for (let i = streamSteps.value.length - 1; i >= 0; i--) {
      if (streamSteps.value[i].type === "stage") {
        return streamSteps.value[i].label || "";
      }
    }
    return "";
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
   * Save the currently streamed content as a message and reset streaming state.
   */
  function _finalizeStream(conversationId: number, aborted = false) {
    if (streamingContent.value) {
      messages.value.push({
        id: Date.now() + 1,
        conversation_id: conversationId,
        role: "assistant",
        content: streamingContent.value,
        created_at: new Date().toISOString(),
      });
    }
    streaming.value = false;
    streamingContent.value = "";
    streamingError.value = null;
    streamSteps.value = [];
    abortController = null;
    stopRequested = false;
  }

  /**
   * Send a message using SSE streaming.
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
    streamSteps.value = [];
    stopRequested = false;

    // Create AbortController for this request
    abortController = new AbortController();

    const url = `/api/conversations/${conversationId}/messages`;
    const body = { content };

    let reader: ReadableStreamDefaultReader<Uint8Array> | null = null;

    try {
      console.log("[ChatStore] sendMessage: fetch starting", url);
      const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
        signal: abortController.signal,
      });

      console.log("[ChatStore] sendMessage: fetch response", response.status, response.ok);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      reader = response.body?.getReader() ?? null;
      if (!reader) throw new Error("No response stream");

      const decoder = new TextDecoder();
      let buffer = "";

      while (!stopRequested) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        // SSE events are separated by blank lines (\r\n\r\n or \n\n)
        const events = buffer.split(/\r\n\r\n|\n\n/);
        // Keep the last potentially incomplete event in the buffer
        buffer = events.pop() || "";

        for (const event of events) {
          let dataStr = "";
          for (const line of event.split(/\r\n|\n/)) {
            if (line.startsWith("data: ")) {
              dataStr += line.slice(6);
            }
          }
          if (!dataStr) continue;
          if (dataStr.trim() === "[DONE]") continue;

          try {
            const parsed = JSON.parse(dataStr);

            if (parsed.error) {
              streamingError.value = parsed.error;
            } else if (parsed.type === "stage") {
              // Stage change event
              streamSteps.value.push({
                type: "stage",
                stage: parsed.stage,
                label: parsed.label,
                timestamp: Date.now(),
              });
            } else if (parsed.type === "tool_call") {
              // Tool call event
              streamSteps.value.push({
                type: "tool_call",
                toolName: parsed.tool_name,
                toolArgs: parsed.tool_args,
                timestamp: Date.now(),
              });
            } else if (parsed.type === "tool_result") {
              // Tool result event
              streamSteps.value.push({
                type: "tool_result",
                toolName: parsed.tool_name,
                result: parsed.result,
                timestamp: Date.now(),
              });
            } else if (parsed.content) {
              streamingContent.value += parsed.content;
            }
          } catch {
            // Non-JSON data, ignore
          }
        }
      }

      console.log("[ChatStore] sendMessage: stream ended normally");
      _finalizeStream(conversationId);
    } catch (err: unknown) {
      console.error("[ChatStore] sendMessage: caught error", err);
      if (stopRequested || (err instanceof DOMException && err.name === "AbortError")) {
        // User cancelled — save whatever was streamed so far
        console.log("[ChatStore] sendMessage: stream aborted by user");
        _finalizeStream(conversationId, true);
      } else {
        const msg = err instanceof Error ? err.message : String(err);
        streamingError.value = msg;
        streaming.value = false;
        streamingContent.value = "";
        streamSteps.value = [];
        abortController = null;
        stopRequested = false;
      }
    } finally {
      // Always release the reader lock
      if (reader) {
        try { reader.releaseLock(); } catch { /* already released */ }
      }
      console.log("[ChatStore] sendMessage: finally block done");
    }
  }

  /** Stop the current streaming response */
  function stopStreaming() {
    stopRequested = true;
    if (abortController) {
      abortController.abort();
    }
  }

  /** Reset all state — call when leaving the chat page */
  function reset() {
    console.log("[ChatStore] reset: streaming=", streaming.value, "abortController=", !!abortController);
    stopStreaming();
    streaming.value = false;
    streamingContent.value = "";
    streamingError.value = null;
    streamSteps.value = [];
    messages.value = [];
    conversations.value = [];
    loading.value = false;
    abortController = null;
    stopRequested = false;
  }

  return {
    conversations,
    messages,
    loading,
    streaming,
    streamingContent,
    streamingError,
    streamingMessage,
    streamSteps,
    currentStageLabel,
    fetchConversations,
    createConversation,
    deleteConversation,
    fetchMessages,
    sendMessage,
    stopStreaming,
    reset,
  };
});
