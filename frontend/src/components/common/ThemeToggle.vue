<script setup lang="ts">
import { usePreferences } from '@/composables/usePreferences'
import AppIcon from './AppIcon.vue'

const { isDark, toggleDark } = usePreferences()
</script>

<template>
  <button
    type="button"
    class="btn-icon"
    aria-label="Dark mode"
    title="Toggle dark mode"
    :aria-pressed="isDark"
    @click="toggleDark"
  >
    <AppIcon :name="isDark ? 'light_mode' : 'dark_mode'" />
  </button>
</template>
