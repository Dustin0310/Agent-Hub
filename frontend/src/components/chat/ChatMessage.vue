<template>
  <div class="mb-4" :class="message.role === 'user' ? 'flex justify-end' : ''">
    <!-- User Message -->
    <div v-if="message.role === 'user'" class="max-w-[70%] bg-base-elevated rounded-card px-4 py-3">
      <p class="text-body text-text-primary whitespace-pre-wrap">{{ message.content }}</p>
    </div>

    <!-- Assistant Message -->
    <div v-else-if="message.role === 'assistant'" class="max-w-[80%]">
      <div class="flex items-start gap-3">
        <div class="w-2 h-2 rounded-full bg-accent mt-2 shrink-0" />
        <div class="flex-1 min-w-0">
          <div class="text-body text-text-primary whitespace-pre-wrap leading-relaxed" v-html="renderedContent" />
        </div>
      </div>
    </div>

    <!-- Tool Call -->
    <div v-else-if="message.role === 'tool'" class="max-w-[80%]">
      <div class="border-l-2 border-accent pl-4">
        <button
          class="flex items-center gap-2 text-caption text-accent mb-2 hover:text-accent-light transition-colors"
          @click="expanded = !expanded"
        >
          <ChevronRight :size="14" :class="{ 'rotate-90': expanded }" class="transition-transform" />
          <span>Tool: {{ toolName }}</span>
        </button>
        <div v-if="expanded" class="bg-base-elevated rounded-card p-3 mb-2">
          <p class="text-caption text-text-secondary font-mono whitespace-pre-wrap">{{ message.content }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";
import { ChevronRight } from "lucide-vue-next";
import { marked } from "marked";
import type { Message } from "@/api/chat";

const props = defineProps<{
  message: Message;
}>();

const expanded = ref(false);

const toolName = computed(() => {
  if (props.message.tool_calls && props.message.tool_calls.length > 0) {
    return props.message.tool_calls[0].name;
  }
  return "Unknown Tool";
});

const renderedContent = computed(() => {
  if (!props.message.content) return "";
  try {
    return marked(props.message.content, { breaks: true });
  } catch {
    return props.message.content;
  }
});
</script>
