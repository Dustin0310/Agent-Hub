<template>
  <Teleport to="body">
    <Transition name="slide-over">
      <div v-if="open" class="fixed inset-0 z-50">
        <!-- Backdrop -->
        <div class="absolute inset-0 bg-black/40 backdrop-blur-sm" @click="$emit('close')" />

        <!-- Panel -->
        <div class="absolute right-0 top-0 bottom-0 w-[440px] bg-base-surface border-l border-subtle shadow-2xl overflow-y-auto">
          <div class="sticky top-0 z-10 flex items-center justify-between px-6 py-4 bg-base-surface/90 backdrop-blur-sm border-b border-subtle">
            <h2 class="font-display text-h3 text-text-primary">{{ title }}</h2>
            <button class="p-1.5 text-text-tertiary hover:text-text-primary transition-colors rounded-sharp hover:bg-base-hover" @click="$emit('close')">
              <X :size="18" />
            </button>
          </div>
          <slot />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { X } from "lucide-vue-next";

defineProps<{
  open: boolean;
  title: string;
}>();

defineEmits<{
  close: [];
}>();
</script>

<style scoped>
.slide-over-enter-active {
  transition: all 250ms cubic-bezier(0, 0, 0.2, 1);
}
.slide-over-leave-active {
  transition: all 150ms cubic-bezier(0.4, 0, 1, 1);
}
.slide-over-enter-from,
.slide-over-leave-to {
  opacity: 0;
}
.slide-over-enter-from .absolute.right-0,
.slide-over-leave-to .absolute.right-0 {
  transform: translateX(100%);
}
</style>
