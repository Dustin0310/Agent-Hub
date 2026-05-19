import { defineStore } from "pinia";
import { ref } from "vue";
import { accessTokenApi, type AccessToken } from "@/api/accessTokens";
import { useToast } from "@/composables/useToast";

export const useAccessTokensStore = defineStore("accessTokens", () => {
  const tokens = ref<AccessToken[]>([]);
  const loading = ref(false);
  const toast = useToast();

  async function fetchTokens() {
    loading.value = true;
    try {
      const { data } = await accessTokenApi.list();
      tokens.value = data;
    } catch {
      toast.error("Failed to load access tokens");
    } finally {
      loading.value = false;
    }
  }

  async function createToken(payload: { name: string; permissions: string }) {
    try {
      const { data } = await accessTokenApi.create(payload);
      tokens.value.unshift(data);
      toast.success("Token generated");
      return data;
    } catch {
      toast.error("Failed to generate token");
      throw undefined;
    }
  }

  async function deleteToken(id: number) {
    try {
      await accessTokenApi.delete(id);
      tokens.value = tokens.value.filter((t) => t.id !== id);
      toast.success("Token deleted");
    } catch {
      toast.error("Failed to delete token");
    }
  }

  async function revokeToken(id: number) {
    try {
      await accessTokenApi.revoke(id);
      const t = tokens.value.find((t) => t.id === id);
      if (t) t.is_active = false;
      toast.success("Token revoked");
    } catch {
      toast.error("Failed to revoke token");
    }
  }

  return { tokens, loading, fetchTokens, createToken, deleteToken, revokeToken };
});
