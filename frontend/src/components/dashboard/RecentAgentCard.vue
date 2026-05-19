<template>
  <div
    class="bg-base-surface border-subtle rounded-card p-5 cursor-pointer transition-all duration-150 ease-default hover:-translate-y-px hover:border-accent/30"
    @click="$emit('click', agent)"
  >
    <div class="flex items-center gap-3 mb-3">
      <div class="w-8 h-8 rounded-full bg-accent/10 flex items-center justify-center">
        <Bot :size="16" class="text-accent" />
      </div>
      <div class="min-w-0">
        <h3 class="text-h3 text-text-primary truncate">{{ agent.name }}</h3>
        <p class="text-overline text-text-tertiary">{{ agent.template?.domain || 'agent' }}</p>
      </div>
    </div>
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-2">
        <div class="w-1.5 h-1.5 rounded-full" :class="agent.is_active ? 'bg-success' : 'bg-text-tertiary'" />
        <span class="text-overline text-text-tertiary">{{ agent.is_active ? 'Active' : 'Inactive' }}</span>
      </div>
      <span v-if="agent.template" class="text-overline text-text-tertiary">{{ agent.template.execution_pattern?.replace('_', ' ') }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Bot } from "lucide-vue-next";
import type { Agent } from "@/api/agents";

defineProps<{
  agent: Agent;
}>();

defineEmits<{
  click: [agent: Agent];
}>();
</script>
