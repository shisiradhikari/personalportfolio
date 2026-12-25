import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getProfile } from '@/api/public'
import type { Profile } from '@/types/api'

/** Shared because the header, footer, About page and article byline all show it. */
export const useProfileStore = defineStore('profile', () => {
  const profile = ref<Profile | null>(null)
  let pending: Promise<void> | null = null

  function load() {
    if (profile.value) return Promise.resolve()
    pending ??= getProfile()
      .then((value) => {
        profile.value = value
      })
      .finally(() => {
        pending = null
      })
    return pending
  }

  return { profile, load }
})
