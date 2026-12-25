import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as api from '@/api/admin'
import { refreshSession, setAccessToken } from '@/api/client'
import type { User } from '@/types/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  let restored = false

  async function login(email: string, password: string) {
    const session = await api.login(email, password)
    setAccessToken(session.access_token)
    user.value = session.user
  }

  /** After a page reload, sign in again from the refresh cookie. */
  async function restore() {
    if (user.value || restored) return
    restored = true
    try {
      user.value = (await refreshSession()).user
    } catch {
      user.value = null
    }
  }

  function clear() {
    setAccessToken(null)
    user.value = null
  }

  async function logout() {
    await api.logout()
    clear()
  }

  return { user, login, restore, clear, logout }
})
