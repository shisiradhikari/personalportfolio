<script setup lang="ts">
defineProps<{ loading: boolean; error: string }>()
defineEmits<{ retry: [] }>()
</script>

<template>
  <div v-if="error" role="alert" class="status-banner is-error flex flex-wrap items-center justify-between gap-gutter-sm">
    <span>{{ error }}</span>
    <button type="button" class="text-label-md underline" @click="$emit('retry')">Try again</button>
  </div>
  <p v-else-if="loading" role="status" class="muted">Loading…</p>
</template>
