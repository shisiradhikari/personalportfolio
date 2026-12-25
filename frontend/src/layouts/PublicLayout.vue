<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import AppIcon from '@/components/common/AppIcon.vue'
import ThemeToggle from '@/components/common/ThemeToggle.vue'
import { usePreferences } from '@/composables/usePreferences'
import { useProfileStore } from '@/stores/profile'

const store = useProfileStore()
const { isWide, fontStep, changeFont } = usePreferences()

const name = computed(() => store.profile?.name ?? 'Shisir Adhikari')
const progress = ref(0)

function updateProgress() {
  const { scrollTop, scrollHeight, clientHeight } = document.documentElement
  const distance = scrollHeight - clientHeight
  progress.value = distance > 0 ? Math.min(1, Math.max(0, scrollTop / distance)) : 0
}

function backToTop() {
  window.scrollTo({ top: 0 })
}

onMounted(() => {
  // Views show their own load errors; the header and footer simply show less.
  store.load().catch(() => {})
  window.addEventListener('scroll', updateProgress, { passive: true })
})
onBeforeUnmount(() => window.removeEventListener('scroll', updateProgress))
</script>

<template>
  <div class="fixed inset-x-0 top-0 z-50 h-1 bg-surface-high" aria-hidden="true">
    <div class="h-full origin-left bg-primary transition-transform" :style="{ transform: `scaleX(${progress})` }" />
  </div>
  <div class="flex min-h-screen flex-col">
    <header class="sticky top-1 z-40 border-b border-outline-variant bg-surface">
      <div class="mx-auto flex max-w-4xl flex-wrap items-center justify-between gap-gutter-md px-page-margin py-gutter-md">
        <RouterLink to="/" class="rounded-sm text-title-md hover:text-primary">{{ name }}</RouterLink>
        <nav aria-label="Primary navigation" class="flex items-center gap-gutter-md md:gap-gutter-lg">
          <RouterLink to="/" class="nav-link">About</RouterLink>
          <RouterLink
            to="/posts"
            class="nav-link"
            :aria-current="$route.path.startsWith('/posts') ? 'page' : undefined"
          >
            Posts
          </RouterLink>
        </nav>
        <div class="flex items-center gap-gutter-xs" role="group" aria-label="Reading preferences">
          <button
            type="button"
            class="btn-icon text-label-md"
            aria-label="Decrease reading text size"
            title="Decrease text size"
            :disabled="fontStep <= -1"
            @click="changeFont(-1)"
          >
            A-
          </button>
          <button
            type="button"
            class="btn-icon text-label-md"
            aria-label="Increase reading text size"
            title="Increase text size"
            :disabled="fontStep >= 2"
            @click="changeFont(1)"
          >
            A+
          </button>
          <button
            type="button"
            class="btn-icon !hidden sm:!inline-flex"
            aria-label="Wide reading width"
            title="Toggle reading width"
            :aria-pressed="isWide"
            @click="isWide = !isWide"
          >
            <AppIcon name="width_normal" />
          </button>
          <ThemeToggle />
        </div>
      </div>
    </header>
    <main id="main-content" class="flex-1">
      <div class="mx-auto px-page-margin py-section" :class="isWide ? 'max-w-4xl' : 'max-w-3xl'">
        <RouterView />
      </div>
    </main>
    <footer class="border-t border-outline-variant">
      <div
        class="mx-auto flex max-w-4xl flex-col items-start justify-between gap-gutter-md px-page-margin py-gutter-xl sm:flex-row sm:items-center"
      >
        <div class="flex flex-col gap-gutter-xs text-body-sm">
          <p>{{ [name, store.profile?.role].filter(Boolean).join(' · ') }}</p>
          <p class="text-on-surface-variant">Built with a minimalist editorial focus on readability and accessibility.</p>
        </div>
        <div class="flex flex-wrap items-center gap-gutter-lg">
          <a v-if="store.profile?.email" :href="`mailto:${store.profile.email}`" class="link-quiet">Email</a>
          <a
            v-for="link in store.profile?.links"
            :key="link.url"
            :href="link.url"
            target="_blank"
            rel="noopener noreferrer"
            class="link-quiet"
            >{{ link.label }}</a
          >
          <button type="button" class="link" @click="backToTop">Back to top</button>
        </div>
      </div>
    </footer>
  </div>
</template>
