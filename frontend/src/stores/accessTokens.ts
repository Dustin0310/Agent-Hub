import { defineStore } from "pinia";
import { ref } from "vue";
import { accessTokenApi, type AccessToken } from "@/api/accessTokens";

export const useAccessTokensStore = defineStore("accessTokens", () => {
  const tokens = ref<AccessToken[]>([]);
  const loading = ref(false);

  async function fetchTokens() {
    loading.value = true;
    try {
      const { data } = await accessTokenApi.list();
      tokens.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function createToken(payload: { name: string; permissions: string }) {
    const { data } = await accessTokenApi.create(payload);
    tokens.value.unshift(data);
    return data;
  }

  async function deleteToken(id: number) {
    await accessTokenApi.delete(id);
    tokens.value = tokens.value.filter((t) => t.id !== id);
  }

  async function revokeToken(id: number) {
    await accessTokenApi.revoke(id);
    const t = tokens.value.find((t) => t.id === id);
    if (t) t.is_active = false;
  }

  return { tokens, loading, fetchTokens, createToken, deleteToken, revokeToken };
});
