<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="show" class="fixed inset-0 z-[100] flex items-center justify-center">
        <!-- Backdrop -->
        <div class="absolute inset-0 bg-black/60 backdrop-blur-sm" @click="$emit('close')" />

        <!-- Modal -->
        <div class="relative bg-base-elevated rounded-modal border border-white/10 shadow-2xl w-full max-w-lg mx-4 animate-fade-in-up">
          <slot />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
defineProps<{
  show: boolean;
}>();

defineEmits<{
  close: [];
}>();
</script>

<style scoped>
.modal-enter-active {
  transition: all 250ms cubic-bezier(0, 0, 0.2, 1);
}
.modal-leave-active {
  transition: all 150ms cubic-bezier(0.4, 0, 1, 1);
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
</style>
