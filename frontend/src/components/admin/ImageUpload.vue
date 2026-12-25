<script setup lang="ts">
import { ref } from 'vue'
import { uploadImage } from '@/api/admin'
import { messageOf } from '@/api/client'
import AppIcon from '@/components/common/AppIcon.vue'

defineProps<{ label: string }>()
const emit = defineEmits<{ uploaded: [url: string] }>()

const input = ref<HTMLInputElement>()
const uploading = ref(false)
const error = ref('')

async function upload() {
  const file = input.value?.files?.[0]
  if (!file) return
  uploading.value = true
  error.value = ''
  try {
    emit('uploaded', (await uploadImage(file)).url)
  } catch (reason) {
    error.value = messageOf(reason)
  } finally {
    uploading.value = false
    // Lets the same file be chosen again after an error.
    if (input.value) input.value.value = ''
  }
}
</script>

<template>
  <div class="flex flex-wrap items-center gap-gutter-sm">
    <input ref="input" type="file" accept="image/jpeg,image/png,image/webp" class="hidden" @change="upload" />
    <button type="button" class="btn-secondary" :disabled="uploading" @click="input?.click()">
      <AppIcon name="upload" />{{ uploading ? 'Uploading…' : label }}
    </button>
    <span v-if="error" role="alert" class="text-body-sm text-error">{{ error }}</span>
  </div>
</template>
