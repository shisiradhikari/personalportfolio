<script setup lang="ts">
import AppIcon from './AppIcon.vue'

defineProps<{ href: string }>()
</script>

<template>
  <a :href="href" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-gutter-xs">
    <span><slot /></span>
    <AppIcon name="open_in_new" />
    <span class="sr-only">(opens in a new tab)</span>
  </a>
</template>
