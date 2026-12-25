<script setup lang="ts">
import { ref } from 'vue'
import { messageOf } from '@/api/client'
import { subscribe } from '@/api/public'
import type { SubscribeSource } from '@/types/api'
import AppIcon from './AppIcon.vue'

const props = defineProps<{ source: SubscribeSource }>()

const email = ref('')
const input = ref<HTMLInputElement>()
const message = ref('')
const failed = ref(false)
const sending = ref(false)

async function submit() {
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim())) {
    failed.value = true
    message.value = 'Please enter a valid email address to subscribe.'
    input.value?.focus()
    return
  }
  sending.value = true
  try {
    message.value = (await subscribe(email.value.trim(), props.source)).message
    failed.value = false
    email.value = ''
  } catch (error) {
    failed.value = true
    message.value = messageOf(error)
  } finally {
    sending.value = false
  }
}
</script>

<template>
  <section aria-labelledby="subscribe-heading" class="card flex flex-col gap-gutter-md !p-gutter-xl">
    <div class="flex flex-col gap-gutter-xs">
      <h2 id="subscribe-heading" class="text-headline-md">Research &amp; Project Updates</h2>
      <p class="muted">Receive occasional notes on AI research, RAG systems, and new projects. No spam.</p>
    </div>
    <form class="flex flex-col gap-gutter-md sm:flex-row sm:items-end" novalidate @submit.prevent="submit">
      <label class="field-label flex-1">
        Email address
        <span class="relative flex items-center">
          <AppIcon name="mail" class="pointer-events-none absolute left-3 text-on-surface-variant" />
          <input
            ref="input"
            v-model="email"
            type="email"
            autocomplete="email"
            placeholder="you@domain.com"
            aria-describedby="newsletter-feedback"
            :aria-invalid="failed"
            class="field !py-gutter-sm !pl-10"
          />
        </span>
      </label>
      <button type="submit" class="btn-primary" :disabled="sending">Subscribe to updates</button>
    </form>
    <p
      id="newsletter-feedback"
      role="status"
      aria-live="polite"
      class="text-body-sm empty:hidden"
      :class="failed ? 'text-error' : 'text-primary'"
    >{{ message }}</p>
  </section>
</template>
