import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { apiKeyApi, type LlmApiKey, type CreateApiKeyRequest } from "@/api/apiKeys";
import { useToast } from "@/composables/useToast";

export const useApiKeysStore = defineStore("apiKeys", () => {
  const keys = ref<LlmApiKey[]>([]);
  const loading = ref(false);
  const toast = useToast();

  const chatKeys = computed(() => keys.value.filter((k) => k.key_type === "chat"));
  const embeddingKeys = computed(() => keys.value.filter((k) => k.key_type === "embedding"));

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
      keys.value.unshift(data);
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
    } catch (e: unknown) {
      const msg = (e as { response?: { data?: { detail?: string } } })?.response?.data?.detail || "Failed to delete API key";
      toast.error(msg);
    }
  }

  async function testKey(id: number): Promise<{ ok: boolean; message: string; response_preview?: string }> {
    try {
      const { data } = await apiKeyApi.test(id);
      if (data.ok) {
        toast.success(data.message);
      } else {
        toast.error(data.message);
      }
      return data;
    } catch {
      toast.error("测试请求失败");
      return { ok: false, message: "测试请求失败" };
    }
  }

  return { keys, chatKeys, embeddingKeys, loading, fetchKeys, createKey, deleteKey, testKey };
});
