<template>
  <div class="flex h-screen w-screen overflow-hidden bg-base">
    <FloatingNav />
    <main class="flex-1 overflow-y-auto ml-12">
      <router-view />
    </main>
    <BrandMark />
  </div>
</template>

<script setup lang="ts">
import FloatingNav from "@/components/layout/FloatingNav.vue";
import BrandMark from "@/components/layout/BrandMark.vue";
</script>
