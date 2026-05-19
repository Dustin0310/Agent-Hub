import { defineStore } from "pinia";
import { ref } from "vue";
import {
  agentTemplateApi,
  type AgentTemplate,
} from "@/api/agentTemplates";

export const useAgentTemplatesStore = defineStore("agentTemplates", () => {
  const templates = ref<AgentTemplate[]>([]);
  const loading = ref(false);

  async function fetchTemplates() {
    loading.value = true;
    try {
      const { data } = await agentTemplateApi.list();
      templates.value = data;
    } finally {
      loading.value = false;
    }
  }

  return { templates, loading, fetchTemplates };
});
