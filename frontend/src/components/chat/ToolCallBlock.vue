<template>
  <div class="border-l-2 border-accent/60 pl-4 py-1">
    <button
      class="flex items-center gap-2 text-caption text-accent mb-1 hover:text-accent-light transition-colors"
      @click="expanded = !expanded"
    >
      <ChevronRight :size="12" :class="{ 'rotate-90': expanded }" class="transition-transform duration-150" />
      <Zap :size="12" />
      <span class="font-medium">{{ toolName }}</span>
    </button>
    <div v-if="expanded" class="space-y-2 mt-2">
      <!-- Tool Arguments -->
      <div v-if="toolArgs" class="bg-base-elevated rounded-sharp p-3">
        <p class="text-overline text-text-tertiary mb-1">INPUT</p>
        <pre class="text-caption text-text-secondary font-mono whitespace-pre-wrap text-xs overflow-x-auto">{{ formatJSON(toolArgs) }}</pre>
      </div>
      <!-- Tool Result -->
      <div v-if="message.content" class="bg-base-elevated rounded-sharp p-3">
        <p class="text-overline text-text-tertiary mb-1">OUTPUT</p>
        <pre class="text-caption text-text-secondary font-mono whitespace-pre-wrap text-xs overflow-x-auto">{{ formatJSON(message.content) }}</pre>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";
import { ChevronRight, Zap } from "lucide-vue-next";
import type { Message } from "@/api/chat";

const props = defineProps<{
  message: Message;
}>();

const expanded = ref(false);

const toolName = computed(() => {
  if (props.message.tool_calls && props.message.tool_calls.length > 0) {
    return props.message.tool_calls[0].name;
  }
  return "Tool Call";
});

const toolArgs = computed(() => {
  if (props.message.tool_calls && props.message.tool_calls.length > 0) {
    return props.message.tool_calls[0].arguments;
  }
  return undefined;
});

function formatJSON(str: string | undefined): string {
  if (!str) return "";
  try {
    return JSON.stringify(JSON.parse(str), null, 2);
  } catch {
    return str;
  }
}
</script>
