<template>
  <button
    class="inline-flex items-center gap-2 px-5 py-2.5 border border-accent/40 rounded-sharp text-caption text-accent font-medium tracking-wide transition-all duration-150 ease-default hover:border-accent hover:bg-accent/5 active:scale-[0.98]"
    :class="[{ 'opacity-50 pointer-events-none': disabled }, sizeClass]"
    :disabled="disabled"
    @click="$emit('click')"
  >
    <slot />
  </button>
</template>

<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(defineProps<{
  disabled?: boolean;
  size?: "sm" | "md" | "lg";
}>(), {
  disabled: false,
  size: "md",
});

defineEmits<{
  click: [];
}>();

const sizeClass = computed(() => {
  switch (props.size) {
    case "sm": return "px-3 py-1.5 text-overline";
    case "lg": return "px-7 py-3 text-body";
    default: return "";
  }
});
</script>
