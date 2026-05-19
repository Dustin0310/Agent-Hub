<template>
  <div class="relative min-h-full">
    <!-- Header -->
    <header class="pt-12 pb-8 px-12">
      <p class="text-overline text-text-tertiary tracking-widest mb-2">BROWSE AGENT PATTERNS</p>
      <h1 class="font-display text-display text-text-primary">Templates</h1>
    </header>

    <!-- Grid -->
    <section class="px-12 pb-12">
      <div v-if="templateStore.loading" class="text-center py-20">
        <p class="text-text-secondary text-body">Loading templates...</p>
      </div>

      <div v-else-if="templateStore.templates.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body">No templates available</p>
      </div>

      <div v-else class="grid grid-cols-3 gap-5">
        <div
          v-for="template in templateStore.templates"
          :key="template.id"
          class="bg-base-surface border-subtle rounded-card p-6 cursor-pointer transition-all duration-150 ease-default hover:-translate-y-px hover:border-accent/30 group"
          @click="selectTemplate(template)"
        >
          <p class="text-overline text-accent tracking-widest mb-3">{{ template.domain.toUpperCase() }}</p>
          <h3 class="text-h3 text-text-primary mb-2 group-hover:text-accent transition-colors duration-150">{{ template.name }}</h3>
          <p class="text-caption text-text-secondary line-clamp-2 mb-4">{{ template.description }}</p>
          <div class="flex items-center gap-4 text-overline text-text-tertiary">
            <span>{{ template.available_skills?.length || 0 }} skills</span>
            <span>{{ template.available_tools?.length || 0 }} tools</span>
            <span class="ml-auto px-2 py-0.5 rounded-sharp bg-base-elevated text-text-tertiary">{{ template.execution_pattern }}</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Detail Slide-over -->
    <TemplateDetail
      v-if="selectedTemplate"
      :template="selectedTemplate"
      @close="selectedTemplate = null"
      @create="handleCreate"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useAgentTemplatesStore } from "@/stores/agentTemplates";
import type { AgentTemplate } from "@/api/agentTemplates";
import TemplateDetail from "@/components/template/TemplateDetail.vue";

const router = useRouter();
const templateStore = useAgentTemplatesStore();
const selectedTemplate = ref<AgentTemplate | null>(null);

onMounted(() => {
  templateStore.fetchTemplates();
});

function selectTemplate(template: AgentTemplate) {
  selectedTemplate.value = template;
}

function handleCreate(templateId: number) {
  selectedTemplate.value = null;
  router.push({ path: "/agents/create", query: { templateId: String(templateId) } });
}
</script>
