<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { messageOf } from '@/api/client'
import AppIcon from '@/components/common/AppIcon.vue'
import ThemeToggle from '@/components/common/ThemeToggle.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const email = ref('')
const password = ref('')
const error = ref('')
const sending = ref(false)

async function submit() {
  sending.value = true
  error.value = ''
  try {
    await auth.login(email.value.trim(), password.value)
    const next = route.query.next
    // Only return to admin pages, never to an address someone put in the link.
    await router.push(typeof next === 'string' && /^\/admin(\/|$)/.test(next) ? next : '/admin')
  } catch (reason) {
    error.value = messageOf(reason)
    password.value = ''
  } finally {
    sending.value = false
  }
}
</script>

<template>
  <div class="flex min-h-screen flex-col">
    <header class="border-b border-outline-variant">
      <div class="mx-auto flex max-w-5xl items-center justify-between px-page-margin py-gutter-md">
        <RouterLink to="/" class="link-quiet inline-flex items-center gap-gutter-xs">
          <AppIcon name="arrow_back" />Back to site
        </RouterLink>
        <ThemeToggle />
      </div>
    </header>
    <main id="main-content" class="flex flex-1 items-center justify-center px-page-margin py-section">
      <div class="flex w-full max-w-sm flex-col gap-gutter-lg">
        <div class="flex flex-col gap-gutter-xs">
          <span class="eyebrow">Shisir Editorial Admin</span>
          <h1 class="text-headline-lg">Sign in</h1>
          <p class="muted">This area is only for the site owner.</p>
        </div>
        <form class="card flex flex-col gap-gutter-md" @submit.prevent="submit">
          <p v-if="error" role="alert" class="status-banner is-error">{{ error }}</p>
          <label class="field-label">
            Email address
            <input v-model="email" type="email" required autocomplete="username" autofocus class="field !py-gutter-sm" />
          </label>
          <label class="field-label">
            Password
            <input
              v-model="password"
              type="password"
              required
              autocomplete="current-password"
              class="field !py-gutter-sm"
            />
          </label>
          <button type="submit" class="btn-primary" :disabled="sending">
            {{ sending ? 'Signing in…' : 'Sign in to admin' }}
          </button>
        </form>
      </div>
    </main>
  </div>
</template>
