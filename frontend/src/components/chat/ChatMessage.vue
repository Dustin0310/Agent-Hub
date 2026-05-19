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
          <div class="text-body text-text-primary leading-relaxed chat-markdown" v-html="renderedContent" />
          <!-- Blinking cursor during streaming -->
          <span v-if="streaming" class="inline-block w-2 h-4 bg-accent/70 animate-pulse ml-0.5 align-middle" />
        </div>
      </div>
    </div>

    <!-- Tool Call -->
    <div v-else-if="message.role === 'tool'" class="max-w-[80%]">
      <ToolCallBlock :message="message" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { marked } from "marked";
import hljs from "highlight.js";
import type { Message } from "@/api/chat";
import ToolCallBlock from "./ToolCallBlock.vue";

const props = defineProps<{
  message: Message;
  streaming?: boolean;
}>();

// Configure marked with highlight.js
const renderer = new marked.Renderer();
renderer.code = function ({ text, lang }: { text: string; lang?: string }) {
  const language = lang && hljs.getLanguage(lang) ? lang : "plaintext";
  const highlighted = hljs.highlight(text, { language }).value;
  return `<pre class="hljs-pre"><code class="hljs language-${language}">${highlighted}</code></pre>`;
};

marked.setOptions({
  renderer,
  breaks: true,
  gfm: true,
});

const renderedContent = computed(() => {
  if (!props.message.content) return "";
  try {
    return marked.parse(props.message.content) as string;
  } catch {
    return props.message.content;
  }
});
</script>

<style>
/* Markdown styling for chat messages */
.chat-markdown p {
  margin-bottom: 0.5rem;
}
.chat-markdown p:last-child {
  margin-bottom: 0;
}
.chat-markdown ul,
.chat-markdown ol {
  padding-left: 1.25rem;
  margin-bottom: 0.5rem;
}
.chat-markdown li {
  margin-bottom: 0.25rem;
}
.chat-markdown h1,
.chat-markdown h2,
.chat-markdown h3 {
  font-weight: 600;
  margin-top: 1rem;
  margin-bottom: 0.5rem;
}
.chat-markdown blockquote {
  border-left: 2px solid var(--color-accent, #C9A96E);
  padding-left: 0.75rem;
  margin: 0.5rem 0;
  color: var(--color-text-secondary, #8E8E93);
}
.chat-markdown table {
  width: 100%;
  border-collapse: collapse;
  margin: 0.5rem 0;
}
.chat-markdown th,
.chat-markdown td {
  border: 1px solid var(--color-subtle, #2A2A35);
  padding: 0.375rem 0.75rem;
  text-align: left;
}
.chat-markdown th {
  background: var(--color-base-elevated, #1A1A25);
  font-weight: 600;
}
.hljs-pre {
  background: var(--color-base-elevated, #1A1A25);
  border-radius: 6px;
  padding: 0.75rem 1rem;
  overflow-x: auto;
  margin: 0.5rem 0;
  font-size: 0.8125rem;
  line-height: 1.5;
}
.hljs-pre code {
  font-family: "JetBrains Mono", monospace;
  background: transparent;
  padding: 0;
}
/* Inline code */
.chat-markdown code:not(.hljs) {
  background: var(--color-base-elevated, #1A1A25);
  padding: 0.125rem 0.375rem;
  border-radius: 4px;
  font-size: 0.8125rem;
  font-family: "JetBrains Mono", monospace;
}
</style>
