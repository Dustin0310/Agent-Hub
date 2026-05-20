<template>
  <div class="border-t border-subtle bg-base-surface px-8 py-4">
    <div class="max-w-3xl mx-auto flex items-end gap-3">
      <div class="flex-1 relative">
        <textarea
          ref="inputRef"
          v-model="inputText"
          class="input-luxury w-full pr-4 resize-none"
          :class="disabled ? 'opacity-50' : ''"
          rows="1"
          placeholder="Message..."
          :disabled="disabled"
          @keydown.enter.exact.prevent="handleSend"
          @input="autoResize"
        />
      </div>
      <!-- Stop button (visible during streaming) -->
      <button
        v-if="isStreaming"
        class="w-10 h-10 rounded-full border border-subtle bg-base-surface flex items-center justify-center shrink-0 transition-all duration-150 ease-default hover:bg-base-elevated cursor-pointer"
        @click="$emit('stop')"
      >
        <Square :size="16" class="text-text-primary" />
      </button>
      <!-- Send button (visible when not streaming) -->
      <button
        v-else
        class="w-10 h-10 rounded-full gold-gradient flex items-center justify-center shrink-0 transition-all duration-150 ease-default"
        :class="[
          inputText.trim() && !disabled
            ? 'hover:-translate-y-px cursor-pointer'
            : 'opacity-30 cursor-not-allowed',
        ]"
        :disabled="!inputText.trim() || disabled"
        @click="handleSend"
      >
        <Send :size="16" class="text-base" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick } from "vue";
import { Send, Square } from "lucide-vue-next";

defineProps<{
  disabled?: boolean;
  isStreaming?: boolean;
}>();

const emit = defineEmits<{
  send: [content: string];
  stop: [];
}>();

const inputText = ref("");
const inputRef = ref<HTMLTextAreaElement | null>(null);

function handleSend() {
  const text = inputText.value.trim();
  if (!text) return;
  emit("send", text);
  inputText.value = "";
  nextTick(autoResize);
}

function autoResize() {
  if (inputRef.value) {
    inputRef.value.style.height = "auto";
    inputRef.value.style.height = Math.min(inputRef.value.scrollHeight, 160) + "px";
  }
}
</script>
