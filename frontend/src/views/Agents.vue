<template>
  <div class="relative min-h-full">
    <!-- Header -->
    <header class="pt-12 pb-8 px-12">
      <div class="flex items-end justify-between">
        <div>
          <p class="text-overline text-text-tertiary tracking-widest mb-2">MY AGENTS</p>
          <h1 class="font-display text-display text-text-primary">Agents</h1>
        </div>
        <button class="btn-gold" @click="$router.push('/agents/create')">
          + New Agent
        </button>
      </div>
    </header>

    <!-- Agent List -->
    <section class="px-12 pb-12">
      <div v-if="agentsStore.loading" class="text-center py-20">
        <p class="text-text-secondary text-body">Loading agents...</p>
      </div>

      <div v-else-if="agentsStore.agents.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body mb-2">No agents yet</p>
        <p class="text-text-tertiary text-caption">Create your first agent from a template</p>
      </div>

      <div v-else class="bg-base-surface border-subtle rounded-card overflow-hidden">
        <div
          v-for="(agent, index) in agentsStore.agents"
          :key="agent.id"
          class="flex items-center px-6 py-4 transition-colors duration-150 ease-default hover:bg-base-hover"
          :class="{ 'border-t border-subtle': index > 0 }"
        >
          <!-- Agent Info -->
          <div class="flex items-center gap-4 flex-1 min-w-0">
            <div class="w-9 h-9 rounded-full bg-accent/10 flex items-center justify-center shrink-0">
              <Bot :size="16" class="text-accent" />
            </div>
            <div class="min-w-0">
              <h3 class="text-body text-text-primary font-medium truncate">{{ agent.name }}</h3>
              <p class="text-overline text-text-tertiary">{{ agent.template?.domain || 'agent' }}</p>
            </div>
          </div>

          <!-- Template Tag -->
          <span class="px-3 py-1 rounded-sharp bg-base-elevated text-overline text-text-tertiary shrink-0">
            {{ agent.template?.name || 'Unknown' }}
          </span>

          <!-- API Key -->
          <span v-if="agent.api_key" class="text-caption text-text-secondary ml-6 shrink-0">
            {{ agent.api_key.name }}
          </span>

          <!-- Status -->
          <div class="flex items-center gap-2 ml-6 shrink-0">
            <div class="w-1.5 h-1.5 rounded-full" :class="agent.is_active ? 'bg-success' : 'bg-text-tertiary'" />
            <span class="text-overline text-text-tertiary">{{ agent.is_active ? 'Active' : 'Inactive' }}</span>
          </div>

          <!-- Actions -->
          <div class="flex items-center gap-1 ml-6 shrink-0">
            <button
              class="p-2 text-text-tertiary hover:text-accent transition-colors duration-150"
              @click="$router.push(`/chat/${agent.id}`)"
              title="Chat"
            >
              <MessageSquare :size="16" />
            </button>
            <button
              class="p-2 text-text-tertiary hover:text-text-primary transition-colors duration-150"
              @click="$router.push(`/agents/${agent.id}/edit`)"
              title="Edit"
            >
              <Edit3 :size="16" />
            </button>
            <button
              class="p-2 text-text-tertiary hover:text-error transition-colors duration-150"
              @click="confirmDelete(agent)"
              title="Delete"
            >
              <Trash2 :size="16" />
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Delete Confirmation Dialog -->
    <Teleport to="body">
      <div v-if="deleteTarget" class="fixed inset-0 z-50 flex items-center justify-center">
        <div class="absolute inset-0 bg-black/60" @click="deleteTarget = null" />
        <div class="relative bg-base-surface border border-white/10 rounded-xl shadow-2xl p-6 w-[400px]">
          <h3 class="text-lg font-semibold text-text-primary mb-2">Delete Agent</h3>
          <p class="text-sm text-text-secondary mb-6">
            Are you sure you want to delete <span class="text-text-primary font-medium">{{ deleteTarget.name }}</span>?
            This action cannot be undone. All conversations will be permanently removed.
          </p>
          <div class="flex justify-end gap-3">
            <button
              class="px-4 py-2 text-sm rounded-lg border border-white/10 text-text-secondary hover:text-text-primary hover:border-white/20 transition-colors"
              @click="deleteTarget = null"
            >
              Cancel
            </button>
            <button
              class="px-4 py-2 text-sm rounded-lg bg-red-600 text-white hover:bg-red-500 transition-colors"
              @click="doDelete"
              :disabled="deleting"
            >
              {{ deleting ? 'Deleting...' : 'Delete' }}
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { Bot, MessageSquare, Edit3, Trash2 } from "lucide-vue-next";
import { useAgentsStore } from "@/stores/agents";
import type { Agent } from "@/api/agents";

const agentsStore = useAgentsStore();
const deleteTarget = ref<Agent | null>(null);
const deleting = ref(false);

onMounted(() => {
  agentsStore.fetchAgents();
});

function confirmDelete(agent: Agent) {
  deleteTarget.value = agent;
}

async function doDelete() {
  if (!deleteTarget.value) return;
  deleting.value = true;
  try {
    await agentsStore.deleteAgent(deleteTarget.value.id);
    deleteTarget.value = null;
  } catch (e) {
    console.error("Delete failed:", e);
  } finally {
    deleting.value = false;
  }
}
</script>
