<template>
  <nav
    class="fixed left-0 top-0 h-full z-50 transition-all duration-250 ease-default"
    :class="expanded ? 'w-40' : 'w-12'"
    @mouseenter="expanded = true"
    @mouseleave="expanded = false"
  >
    <div class="glass h-full flex flex-col items-center pt-8 pb-6 border-r border-subtle">
      <!-- Logo -->
      <div class="mb-10 flex items-center justify-center w-8 h-8">
        <div class="w-3 h-3 rounded-full gold-gradient" />
      </div>

      <!-- Nav Items -->
      <div class="flex-1 flex flex-col items-center gap-2">
        <NavItem
          v-for="item in navItems"
          :key="item.path"
          :icon="item.icon"
          :label="item.label"
          :active="currentRoute === item.path"
          :expanded="expanded"
          @click="navigate(item.path)"
        />
      </div>

      <!-- Bottom -->
      <div class="flex flex-col items-center gap-2">
        <NavItem
          :icon="Settings"
          label="Settings"
          :active="currentRoute === '/api-keys'"
          :expanded="expanded"
          @click="navigate('/api-keys')"
        />
      </div>
    </div>
  </nav>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import { LayoutDashboard, Blocks, Bot, BookOpen, Database, Settings } from "lucide-vue-next";
import NavItem from "./NavItem.vue";

const router = useRouter();
const route = useRoute();
const expanded = ref(false);

const navItems = [
  { icon: LayoutDashboard, label: "Overview", path: "/" },
  { icon: Blocks, label: "Templates", path: "/templates" },
  { icon: Bot, label: "Agents", path: "/agents" },
  { icon: BookOpen, label: "Knowledge", path: "/knowledge" },
  { icon: Database, label: "Databases", path: "/databases" },
];

const currentRoute = computed(() => {
  const p = route.path;
  if (p.startsWith("/agents")) return "/agents";
  if (p.startsWith("/knowledge")) return "/knowledge";
  if (p.startsWith("/databases")) return "/databases";
  if (p.startsWith("/api-keys")) return "/api-keys";
  return p;
});

function navigate(path: string) {
  router.push(path);
  expanded.value = false;
}
</script>
