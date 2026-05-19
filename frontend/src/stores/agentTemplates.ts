import { defineStore } from "pinia";
import { ref } from "vue";
import {
  agentTemplateApi,
  type AgentTemplate,
} from "@/api/agentTemplates";
import { useToast } from "@/composables/useToast";

export const useAgentTemplatesStore = defineStore("agentTemplates", () => {
  const templates = ref<AgentTemplate[]>([]);
  const loading = ref(false);
  const toast = useToast();

  async function fetchTemplates() {
    loading.value = true;
    try {
      const { data } = await agentTemplateApi.list();
      templates.value = data;
    } catch {
      toast.error("Failed to load templates");
    } finally {
      loading.value = false;
    }
  }

  return { templates, loading, fetchTemplates };
});
