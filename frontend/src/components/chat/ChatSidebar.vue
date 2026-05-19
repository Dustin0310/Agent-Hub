<template>
  <div class="w-[260px] border-r border-subtle bg-base-surface flex flex-col shrink-0">
    <!-- Agent Info -->
    <div class="p-5 border-b border-subtle">
      <div class="flex items-center gap-3 mb-4">
        <div class="w-8 h-8 rounded-full bg-accent/10 flex items-center justify-center">
          <Bot :size="16" class="text-accent" />
        </div>
        <div class="min-w-0">
          <p class="text-body text-text-primary font-medium truncate">Agent #{{ agentId }}</p>
        </div>
      </div>
      <button class="btn-gold w-full text-center" @click="$emit('newChat')">
        + New Chat
      </button>
    </div>

    <!-- Conversations -->
    <div class="flex-1 overflow-y-auto p-3">
      <p class="text-overline text-text-tertiary tracking-widest px-2 mb-2">CONVERSATIONS</p>
      <div class="space-y-0.5">
        <button
          v-for="conv in conversations"
          :key="conv.id"
          class="w-full text-left px-3 py-2.5 rounded-sharp transition-all duration-150 ease-default group"
          :class="[
            activeId === conv.id
              ? 'bg-base-hover text-text-primary border-l-2 border-accent'
              : 'text-text-secondary hover:text-text-primary hover:bg-base-hover',
          ]"
          @click="$emit('select', conv.id)"
        >
          <p class="text-caption truncate">{{ conv.title }}</p>
          <p class="text-overline text-text-tertiary mt-0.5">{{ formatTime(conv.updated_at) }}</p>
        </button>
      </div>

      <div v-if="conversations.length === 0" class="text-center py-8">
        <p class="text-caption text-text-tertiary">No conversations yet</p>
      </div>
    </div>

    <!-- Bottom -->
    <div class="p-4 border-t border-subtle">
      <button
        class="w-full flex items-center gap-2 px-3 py-2 text-caption text-text-tertiary hover:text-text-primary transition-colors"
        @click="$emit('newChat')"
      >
        <Settings :size="14" />
        <span>Agent Settings</span>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Bot, Settings } from "lucide-vue-next";
import type { Conversation } from "@/api/chat";

defineProps<{
  agentId: number;
  conversations: Conversation[];
  activeId: number | null;
}>();

defineEmits<{
  newChat: [];
  select: [id: number];
  delete: [id: number];
}>();

function formatTime(dateStr: string) {
  const date = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  if (diffMins < 1) return "Just now";
  if (diffMins < 60) return `${diffMins}m ago`;
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours}h ago`;
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}
</script>
