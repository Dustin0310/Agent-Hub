<template>
  <Teleport to="body">
    <div class="fixed top-6 right-6 z-[9999] flex flex-col gap-3 pointer-events-none">
      <TransitionGroup name="toast">
        <div
          v-for="toast in toasts"
          :key="toast.id"
          class="pointer-events-auto flex items-center gap-3 px-5 py-3 rounded-card shadow-lg max-w-sm"
          :class="[
            toast.type === 'error' ? 'bg-error/90 text-white' : '',
            toast.type === 'success' ? 'bg-success/90 text-white' : '',
            toast.type === 'info' ? 'bg-base-elevated text-text-primary border border-subtle' : '',
          ]"
        >
          <CheckCircle v-if="toast.type === 'success'" :size="16" class="shrink-0" />
          <AlertCircle v-else-if="toast.type === 'error'" :size="16" class="shrink-0" />
          <Info v-else :size="16" class="shrink-0 text-accent" />
          <p class="text-caption">{{ toast.message }}</p>
          <button class="ml-auto text-current/60 hover:text-current shrink-0" @click="dismiss(toast.id)">
            <X :size="14" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { CheckCircle, AlertCircle, Info, X } from "lucide-vue-next";
import { useToast } from "@/composables/useToast";

const { toasts, dismiss } = useToast();
</script>

<style scoped>
.toast-enter-active {
  transition: all 250ms cubic-bezier(0, 0, 0.2, 1);
}
.toast-leave-active {
  transition: all 150ms cubic-bezier(0.4, 0, 1, 1);
}
.toast-enter-from {
  opacity: 0;
  transform: translateX(20px);
}
.toast-leave-to {
  opacity: 0;
  transform: translateX(20px) scale(0.95);
}
</style>
