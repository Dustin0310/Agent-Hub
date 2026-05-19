<template>
  <div
    class="bg-base-surface border-subtle rounded-card p-5 transition-all duration-150 ease-default hover:-translate-y-px"
    :class="{ 'border-l-2 border-l-accent': highlight }"
  >
    <p class="text-overline text-text-tertiary tracking-widest mb-1">{{ label }}</p>
    <p class="font-display text-h1 text-text-primary">{{ value }}</p>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  label: string;
  value: number;
  highlight?: boolean;
}>();
</script>
