<script lang="ts">
import call from '@material-symbols/svg-400/outlined/call.svg?raw'
import mail from '@material-symbols/svg-400/outlined/mail.svg?raw'
import open_in_new from '@material-symbols/svg-400/outlined/open_in_new.svg?raw'
import dark_mode from '@material-symbols/svg-400/outlined/dark_mode.svg?raw'
import light_mode from '@material-symbols/svg-400/outlined/light_mode.svg?raw'
import width_normal from '@material-symbols/svg-400/outlined/width_normal.svg?raw'
import arrow_back from '@material-symbols/svg-400/outlined/arrow_back.svg?raw'
import link from '@material-symbols/svg-400/outlined/link.svg?raw'
import check from '@material-symbols/svg-400/outlined/check.svg?raw'
import search from '@material-symbols/svg-400/outlined/search.svg?raw'
import add from '@material-symbols/svg-400/outlined/add.svg?raw'
import remove from '@material-symbols/svg-400/outlined/delete.svg?raw'
import content_copy from '@material-symbols/svg-400/outlined/content_copy.svg?raw'
import logout from '@material-symbols/svg-400/outlined/logout.svg?raw'
import upload from '@material-symbols/svg-400/outlined/upload.svg?raw'

const icons = {
  call,
  mail,
  open_in_new,
  dark_mode,
  light_mode,
  width_normal,
  arrow_back,
  link,
  check,
  search,
  add,
  delete: remove,
  content_copy,
  logout,
  upload,
}
export type IconName = keyof typeof icons
</script>

<script setup lang="ts">
defineProps<{ name: IconName }>()
</script>

<template>
  <!-- bundled SVG files, not user content -->
  <span class="icon" aria-hidden="true" v-html="icons[name]" />
</template>

<style scoped>
.icon {
  display: inline-block;
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}
.icon :deep(svg) {
  width: 100%;
  height: 100%;
  fill: currentColor;
}
</style>
