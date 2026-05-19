import { defineStore } from "pinia";
import { ref } from "vue";
import { chatApi, type Conversation, type Message } from "@/api/chat";

export const useChatStore = defineStore("chat", () => {
  const conversations = ref<Conversation[]>([]);
  const messages = ref<Message[]>([]);
  const loading = ref(false);
  const streaming = ref(false);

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

  async function sendMessage(conversationId: number, content: string) {
    messages.value.push({
      id: Date.now(),
      conversation_id: conversationId,
      role: "user",
      content,
      created_at: new Date().toISOString(),
    });
    streaming.value = true;
    try {
      const { data } = await chatApi.sendMessage(conversationId, content);
      if (data) messages.value.push(data as Message);
    } finally {
      streaming.value = false;
    }
  }

  return {
    conversations,
    messages,
    loading,
    streaming,
    fetchConversations,
    createConversation,
    deleteConversation,
    fetchMessages,
    sendMessage,
  };
});
