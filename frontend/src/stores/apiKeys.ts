import { defineStore } from "pinia";
import { ref } from "vue";
import { apiKeyApi, type LlmApiKey, type CreateApiKeyRequest } from "@/api/apiKeys";
import { useToast } from "@/composables/useToast";

export const useApiKeysStore = defineStore("apiKeys", () => {
  const keys = ref<LlmApiKey[]>([]);
  const loading = ref(false);
  const toast = useToast();

  async function fetchKeys() {
    loading.value = true;
    try {
      const { data } = await apiKeyApi.list();
      keys.value = data;
    } catch (e: unknown) {
      toast.error("Failed to load API keys");
    } finally {
      loading.value = false;
    }
  }

  async function createKey(payload: CreateApiKeyRequest) {
    try {
      const { data } = await apiKeyApi.create(payload);
      keys.value.push(data);
      toast.success("API key created");
      return data;
    } catch (e: unknown) {
      toast.error("Failed to create API key");
      throw e;
    }
  }

  async function deleteKey(id: number) {
    try {
      await apiKeyApi.delete(id);
      keys.value = keys.value.filter((k) => k.id !== id);
      toast.success("API key deleted");
    } catch {
      toast.error("Failed to delete API key");
    }
  }

  return { keys, loading, fetchKeys, createKey, deleteKey };
});
