<template>
  <button
    class="group relative flex items-center w-full px-3 py-2.5 rounded-sharp transition-all duration-150 ease-default"
    :class="[
      active
        ? 'bg-accent/10 text-accent'
        : 'text-text-secondary hover:text-text-primary hover:bg-base-hover',
      expanded ? 'justify-start gap-3' : 'justify-center',
    ]"
    @click="$emit('click')"
  >
    <component :is="icon" :size="18" class="shrink-0" />
    <span
      v-if="expanded"
      class="text-caption tracking-wide whitespace-nowrap overflow-hidden transition-opacity duration-150"
    >
      {{ label }}
    </span>
    <div
      v-if="active && !expanded"
      class="absolute left-0 w-0.5 h-5 gold-gradient rounded-full"
    />
  </button>
</template>

<script setup lang="ts">
import type { Component } from "vue";

defineProps<{
  icon: Component;
  label: string;
  active: boolean;
  expanded: boolean;
}>();

defineEmits<{
  click: [];
}>();
</script>
