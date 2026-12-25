<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { messageOf } from '@/api/client'
import AppIcon from '@/components/common/AppIcon.vue'
import ThemeToggle from '@/components/common/ThemeToggle.vue'
import { useAuthStore } from '@/stores/auth'

/** With `back`, shows the focused editor header instead of the section tabs. */
defineProps<{ footer: string; back?: string; narrow?: boolean }>()

const auth = useAuthStore()
const router = useRouter()
const logoutError = ref('')

async function logout() {
  // Leave first, so an editor can ask about unsaved changes while still signed in.
  if (await router.push('/')) return
  try {
    await auth.logout()
  } catch (error) {
    logoutError.value = messageOf(error)
    window.alert(`You are still signed in. ${logoutError.value}`)
  }
}
</script>

<template>
  <div class="flex min-h-screen flex-col">
    <header class="sticky top-0 z-40 border-b border-outline-variant bg-surface">
      <div class="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-gutter-md px-page-margin py-gutter-md">
        <div v-if="back" class="flex flex-wrap items-center gap-gutter-md">
          <RouterLink to="/admin" class="link-quiet inline-flex items-center gap-gutter-xs">
            <AppIcon name="arrow_back" />Back to Admin
          </RouterLink>
          <span class="text-outline-variant" aria-hidden="true">|</span>
          <span class="text-title-md">{{ back }}</span>
          <slot name="status" />
        </div>
        <template v-else>
          <div class="flex items-center gap-gutter-sm">
            <span class="text-title-md">Shisir Adhikari</span>
            <span class="chip !text-secondary">Admin</span>
          </div>
          <nav aria-label="Admin sections" class="flex flex-wrap items-center gap-gutter-md md:gap-gutter-lg">
            <RouterLink to="/admin" class="nav-link">Posts</RouterLink>
            <RouterLink to="/admin/profile" class="nav-link">Projects &amp; Profile</RouterLink>
            <RouterLink to="/admin/subscribers" class="nav-link">Subscribers</RouterLink>
          </nav>
        </template>
        <div class="flex flex-wrap items-center gap-gutter-sm">
          <slot name="actions" />
          <ThemeToggle />
          <button type="button" class="btn-icon" aria-label="Sign out" title="Sign out" @click="logout">
            <AppIcon name="logout" />
          </button>
        </div>
      </div>
    </header>
    <main id="main-content" class="flex-1">
      <div
        class="mx-auto flex flex-col gap-gutter-xl px-page-margin py-gutter-xl"
        :class="narrow ? 'max-w-3xl' : 'max-w-5xl'"
      >
        <slot />
      </div>
    </main>
    <footer class="border-t border-outline-variant">
      <div class="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-gutter-md px-page-margin py-gutter-lg">
        <p class="muted">Shisir Editorial Admin · {{ footer }}</p>
        <div class="flex items-center gap-gutter-lg">
          <RouterLink to="/" class="link">About</RouterLink>
          <RouterLink to="/posts" class="link">Posts</RouterLink>
        </div>
      </div>
    </footer>
  </div>
</template>
