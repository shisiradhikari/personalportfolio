<script setup lang="ts">
defineProps<{ html: string }>()
</script>

<template>
  <!-- sanitized in utils/markdown.ts -->
  <div class="prose-article" v-html="html" />
</template>
