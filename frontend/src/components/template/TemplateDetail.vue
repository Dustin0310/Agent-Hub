<template>
  <Transition name="slide-over">
    <div v-if="template" class="fixed inset-0 z-50 flex justify-end">
      <!-- Backdrop -->
      <div class="absolute inset-0 bg-black/40" @click="$emit('close')" />

      <!-- Panel -->
      <div class="relative w-[400px] bg-base-surface h-full overflow-y-auto border-l border-subtle">
        <div class="p-8">
          <!-- Close -->
          <button
            class="absolute top-6 right-6 text-text-tertiary hover:text-text-primary transition-colors"
            @click="$emit('close')"
          >
            <X :size="18" />
          </button>

          <!-- Content -->
          <p class="text-overline text-accent tracking-widest mb-2">{{ template.domain.toUpperCase() }}</p>
          <h2 class="font-display text-h2 text-text-primary mb-4">{{ template.name }}</h2>
          <p class="text-body text-text-secondary mb-8">{{ template.description }}</p>

          <!-- System Prompt Preview -->
          <div class="mb-8">
            <p class="text-overline text-text-tertiary tracking-widest mb-3">PRESET PROMPT</p>
            <div class="bg-base-elevated rounded-card p-4 max-h-40 overflow-y-auto">
              <p class="text-caption text-text-secondary whitespace-pre-wrap">{{ template.preset_system_prompt }}</p>
            </div>
          </div>

          <!-- Skills -->
          <div class="mb-8">
            <p class="text-overline text-text-tertiary tracking-widest mb-3">AVAILABLE SKILLS</p>
            <div class="space-y-2">
              <div
                v-for="skill in template.available_skills || []"
                :key="skill.id"
                class="bg-base-elevated rounded-card px-4 py-3"
              >
                <p class="text-caption text-text-primary font-medium">{{ skill.name }}</p>
                <p class="text-overline text-text-tertiary mt-1">{{ skill.description }}</p>
              </div>
            </div>
          </div>

          <!-- Tools -->
          <div class="mb-8">
            <p class="text-overline text-text-tertiary tracking-widest mb-3">AVAILABLE TOOLS</p>
            <div class="space-y-2">
              <div
                v-for="tool in template.available_tools || []"
                :key="tool.id"
                class="bg-base-elevated rounded-card px-4 py-3"
              >
                <p class="text-caption text-text-primary font-medium">{{ tool.name }}</p>
                <p class="text-overline text-text-tertiary mt-1">{{ tool.description }}</p>
              </div>
            </div>
          </div>

          <!-- Execution Pattern -->
          <div class="mb-8">
            <p class="text-overline text-text-tertiary tracking-widest mb-3">EXECUTION PATTERN</p>
            <div class="bg-base-elevated rounded-card px-4 py-3">
              <p class="text-caption text-accent">{{ template.execution_pattern }}</p>
            </div>
          </div>

          <!-- Create Button -->
          <button class="btn-gold w-full" @click="$emit('create', template.id)">
            Create Agent from Template
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { X } from "lucide-vue-next";
import type { AgentTemplate } from "@/api/agentTemplates";

defineProps<{
  template: AgentTemplate;
}>();

defineEmits<{
  close: [];
  create: [templateId: number];
}>();
</script>

<style scoped>
.slide-over-enter-active {
  transition: all 400ms cubic-bezier(0, 0, 0.2, 1);
}
.slide-over-leave-active {
  transition: all 250ms cubic-bezier(0.4, 0, 1, 1);
}
.slide-over-enter-from,
.slide-over-leave-to {
  opacity: 0;
}
.slide-over-enter-from > div:last-child,
.slide-over-leave-to > div:last-child {
  transform: translateX(100%);
}
</style>
