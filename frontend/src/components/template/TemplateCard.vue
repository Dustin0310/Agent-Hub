<template>
  <div
    class="bg-base-surface border-subtle rounded-card p-6 cursor-pointer transition-all duration-150 ease-default hover:-translate-y-px hover:border-accent/30 group"
    @click="$emit('select', template)"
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
</template>

<script setup lang="ts">
import type { AgentTemplate } from "@/api/agentTemplates";

defineProps<{
  template: AgentTemplate;
}>();

defineEmits<{
  select: [template: AgentTemplate];
}>();
</script>
