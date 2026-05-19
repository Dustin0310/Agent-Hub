import { defineStore } from "pinia";
import { ref } from "vue";
import { agentApi, type Agent, type CreateAgentRequest } from "@/api/agents";

export const useAgentsStore = defineStore("agents", () => {
  const agents = ref<Agent[]>([]);
  const loading = ref(false);

  async function fetchAgents() {
    loading.value = true;
    try {
      const { data } = await agentApi.list();
      agents.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function createAgent(payload: CreateAgentRequest) {
    const { data } = await agentApi.create(payload);
    agents.value.push(data);
    return data;
  }

  async function updateAgent(id: number, payload: Partial<CreateAgentRequest>) {
    const { data } = await agentApi.update(id, payload);
    const idx = agents.value.findIndex((a) => a.id === id);
    if (idx !== -1) agents.value[idx] = data;
    return data;
  }

  async function deleteAgent(id: number) {
    await agentApi.delete(id);
    agents.value = agents.value.filter((a) => a.id !== id);
  }

  return { agents, loading, fetchAgents, createAgent, updateAgent, deleteAgent };
});
