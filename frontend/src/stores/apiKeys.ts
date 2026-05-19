import { defineStore } from "pinia";
import { ref } from "vue";
import { apiKeyApi, type LlmApiKey, type CreateApiKeyRequest } from "@/api/apiKeys";

export const useApiKeysStore = defineStore("apiKeys", () => {
  const keys = ref<LlmApiKey[]>([]);
  const loading = ref(false);

  async function fetchKeys() {
    loading.value = true;
    try {
      const { data } = await apiKeyApi.list();
      keys.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function createKey(payload: CreateApiKeyRequest) {
    const { data } = await apiKeyApi.create(payload);
    keys.value.push(data);
    return data;
  }

  async function deleteKey(id: number) {
    await apiKeyApi.delete(id);
    keys.value = keys.value.filter((k) => k.id !== id);
  }

  return { keys, loading, fetchKeys, createKey, deleteKey };
});
