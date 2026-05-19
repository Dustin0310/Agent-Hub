<template>
  <div class="p-5 space-y-4">
    <div class="flex items-center justify-between mb-2">
      <p class="text-overline text-text-tertiary tracking-widest">AGENT CONFIG</p>
      <button class="text-text-tertiary hover:text-text-primary transition-colors" @click="$emit('close')">
        <X :size="16" />
      </button>
    </div>

    <div v-if="agent">
      <!-- Name -->
      <div class="mb-4">
        <p class="text-overline text-text-tertiary mb-1">NAME</p>
        <p class="text-body text-text-primary font-medium">{{ agent.name }}</p>
      </div>

      <!-- Template -->
      <div v-if="agent.template" class="mb-4">
        <p class="text-overline text-text-tertiary mb-1">TEMPLATE</p>
        <div class="flex items-center gap-2">
          <span class="text-caption text-text-secondary">{{ agent.template.name }}</span>
          <span class="px-2 py-0.5 rounded-sharp bg-accent/10 text-overline text-accent">{{ agent.template.domain }}</span>
        </div>
      </div>

      <!-- Execution Pattern -->
      <div v-if="agent.template" class="mb-4">
        <p class="text-overline text-text-tertiary mb-1">PATTERN</p>
        <span class="px-2 py-0.5 rounded-sharp bg-base-elevated text-overline text-text-secondary">
          {{ agent.template.execution_pattern?.replace('_', ' ').toUpperCase() }}
        </span>
      </div>

      <!-- API Key -->
      <div v-if="agent.api_key" class="mb-4">
        <p class="text-overline text-text-tertiary mb-1">API KEY</p>
        <p class="text-caption text-text-secondary">{{ agent.api_key.name }} ({{ agent.api_key.provider }})</p>
      </div>

      <!-- Custom Prompt -->
      <div v-if="agent.custom_prompt" class="mb-4">
        <p class="text-overline text-text-tertiary mb-1">CUSTOM PROMPT</p>
        <div class="bg-base-elevated rounded-sharp p-3 max-h-32 overflow-y-auto">
          <p class="text-caption text-text-secondary whitespace-pre-wrap">{{ agent.custom_prompt }}</p>
        </div>
      </div>

      <!-- Skills -->
      <div v-if="agent.enabled_skills?.length" class="mb-4">
        <p class="text-overline text-text-tertiary mb-2">SKILLS</p>
        <div class="flex flex-wrap gap-1">
          <span
            v-for="s in agent.enabled_skills"
            :key="s"
            class="px-2 py-0.5 rounded-sharp bg-accent/10 text-overline text-accent"
          >
            {{ s }}
          </span>
        </div>
      </div>

      <!-- Tools -->
      <div v-if="agent.enabled_tools?.length" class="mb-4">
        <p class="text-overline text-text-tertiary mb-2">TOOLS</p>
        <div class="flex flex-wrap gap-1">
          <span
            v-for="t in agent.enabled_tools"
            :key="t"
            class="px-2 py-0.5 rounded-sharp bg-base-elevated text-overline text-text-secondary"
          >
            {{ t }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { X } from "lucide-vue-next";
import type { Agent } from "@/api/agents";

defineProps<{
  agent: Agent | null;
}>();

defineEmits<{
  close: [];
}>();
</script>
