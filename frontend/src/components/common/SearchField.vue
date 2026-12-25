<script setup lang="ts">
import AppIcon from './AppIcon.vue'

defineProps<{ label: string; placeholder: string }>()
const model = defineModel<string>({ required: true })
</script>

<template>
  <label class="relative flex items-center">
    <span class="sr-only">{{ label }}</span>
    <AppIcon name="search" class="pointer-events-none absolute left-3 text-on-surface-variant" />
    <input v-model="model" type="search" maxlength="100" :placeholder="placeholder" class="field !pl-10" />
  </label>
</template>
