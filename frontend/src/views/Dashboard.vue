<template>
  <div class="relative min-h-full subtle-glow">
    <!-- Header -->
    <header class="pt-12 pb-8 px-12">
      <div class="flex items-end justify-between">
        <div>
          <p class="text-overline text-text-tertiary tracking-widest mb-2">DASHBOARD</p>
          <h1 class="font-display text-display text-text-primary">Overview</h1>
        </div>
        <p class="text-caption text-text-tertiary">{{ currentDate }}</p>
      </div>
    </header>

    <!-- Stats -->
    <section class="px-12 pb-8">
      <div class="grid grid-cols-4 gap-4">
        <StatCard
          v-for="(stat, i) in stats"
          :key="stat.label"
          :label="stat.label"
          :value="stat.value"
          :highlight="i === 0"
        />
      </div>
    </section>

    <!-- Recent Agents -->
    <section class="px-12 pb-12">
      <div class="flex items-center justify-between mb-6">
        <h2 class="font-display text-h2 text-text-primary">Recent Agents</h2>
        <button class="btn-gold" @click="$router.push('/agents/create')">
          + Create Agent
        </button>
      </div>

      <div v-if="agentsStore.agents.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body mb-2">No agents yet</p>
        <p class="text-text-tertiary text-caption">Create your first agent from a template</p>
      </div>

      <div v-else class="grid grid-cols-3 gap-4">
        <div
          v-for="agent in recentAgents"
          :key="agent.id"
          class="bg-base-surface border-subtle rounded-card p-5 cursor-pointer transition-all duration-150 ease-default hover:-translate-y-px hover:border-accent/30"
          @click="$router.push(`/chat/${agent.id}`)"
        >
          <div class="flex items-center gap-3 mb-3">
            <div class="w-8 h-8 rounded-full bg-accent/10 flex items-center justify-center">
              <Bot :size="16" class="text-accent" />
            </div>
            <div>
              <h3 class="text-h3 text-text-primary">{{ agent.name }}</h3>
              <p class="text-overline text-text-tertiary">{{ agent.template?.domain || 'agent' }}</p>
            </div>
          </div>
          <p class="text-caption text-text-secondary">Click to start conversation</p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { Bot } from "lucide-vue-next";
import { useAgentsStore } from "@/stores/agents";
import { statsApi, type Stats } from "@/api/stats";
import StatCard from "@/components/dashboard/StatCard.vue";

const agentsStore = useAgentsStore();
const statsData = ref<Stats | null>(null);

onMounted(async () => {
  agentsStore.fetchAgents();
  try {
    const { data } = await statsApi.getStats();
    statsData.value = data;
  } catch {
    // Stats will show 0 if API fails
  }
});

const currentDate = computed(() => {
  return new Date().toLocaleDateString("en-US", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
  });
});

const stats = computed(() => [
  { label: "AGENTS", value: statsData.value?.agent_count ?? 0 },
  { label: "TEMPLATES", value: statsData.value?.template_count ?? 0 },
  { label: "API KEYS", value: statsData.value?.api_key_count ?? 0 },
  { label: "CONVERSATIONS", value: statsData.value?.conversation_count ?? 0 },
]);

const recentAgents = computed(() => agentsStore.agents.slice(0, 6));
</script>
