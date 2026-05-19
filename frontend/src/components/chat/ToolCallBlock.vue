<template>
  <div class="border-l-2 border-accent/60 pl-4 py-1">
    <button
      class="flex items-center gap-2 text-caption text-accent mb-1 hover:text-accent-light transition-colors"
      @click="expanded = !expanded"
    >
      <ChevronRight :size="12" :class="{ 'rotate-90': expanded }" class="transition-transform duration-150" />
      <Zap :size="12" />
      <span class="font-medium">{{ name }}</span>
      <span v-if="duration" class="text-text-tertiary ml-1">{{ duration }}ms</span>
    </button>
    <div v-if="expanded" class="space-y-2 mt-2">
      <!-- Arguments -->
      <div v-if="arguments" class="bg-base-elevated rounded-sharp p-3">
        <p class="text-overline text-text-tertiary mb-1">INPUT</p>
        <pre class="text-caption text-text-secondary font-mono whitespace-pre-wrap text-xs overflow-x-auto">{{ formatJSON(arguments) }}</pre>
      </div>
      <!-- Result -->
      <div v-if="result" class="bg-base-elevated rounded-sharp p-3">
        <p class="text-overline text-text-tertiary mb-1">OUTPUT</p>
        <pre class="text-caption text-text-secondary font-mono whitespace-pre-wrap text-xs overflow-x-auto">{{ formatJSON(result) }}</pre>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { ChevronRight, Zap } from "lucide-vue-next";

defineProps<{
  name: string;
  arguments?: string;
  result?: string;
  duration?: number;
}>();

const expanded = ref(false);

function formatJSON(str: string | undefined): string {
  if (!str) return "";
  try {
    return JSON.stringify(JSON.parse(str), null, 2);
  } catch {
    return str;
  }
}
</script>
