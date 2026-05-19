import { defineStore } from "pinia";
import { ref } from "vue";
import { agentApi, type Agent, type CreateAgentRequest } from "@/api/agents";
import { useToast } from "@/composables/useToast";

export const useAgentsStore = defineStore("agents", () => {
  const agents = ref<Agent[]>([]);
  const loading = ref(false);
  const toast = useToast();

  async function fetchAgents() {
    loading.value = true;
    try {
      const { data } = await agentApi.list();
      agents.value = data;
    } catch {
      toast.error("Failed to load agents");
    } finally {
      loading.value = false;
    }
  }

  async function createAgent(payload: CreateAgentRequest) {
    try {
      const { data } = await agentApi.create(payload);
      agents.value.push(data);
      toast.success("Agent created");
      return data;
    } catch {
      toast.error("Failed to create agent");
      throw undefined;
    }
  }

  async function updateAgent(id: number, payload: Partial<CreateAgentRequest>) {
    try {
      const { data } = await agentApi.update(id, payload);
      const idx = agents.value.findIndex((a) => a.id === id);
      if (idx !== -1) agents.value[idx] = data;
      toast.success("Agent updated");
      return data;
    } catch {
      toast.error("Failed to update agent");
      throw undefined;
    }
  }

  async function deleteAgent(id: number) {
    try {
      await agentApi.delete(id);
      agents.value = agents.value.filter((a) => a.id !== id);
      toast.success("Agent deleted");
    } catch {
      toast.error("Failed to delete agent");
    }
  }

  return { agents, loading, fetchAgents, createAgent, updateAgent, deleteAgent };
});
