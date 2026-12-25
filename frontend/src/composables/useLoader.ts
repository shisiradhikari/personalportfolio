import { ref } from 'vue'
import { ApiError, messageOf } from '@/api/client'

/** Loading and error state for one request. Only the latest call may update the state. */
export function useLoader() {
  const loading = ref(false)
  const error = ref('')
  const notFound = ref(false)
  let latest = 0

  async function run<T>(task: () => Promise<T>, apply: (result: T) => void) {
    const call = ++latest
    loading.value = true
    error.value = ''
    notFound.value = false
    try {
      const result = await task()
      if (call === latest) apply(result)
    } catch (reason) {
      if (call !== latest) return
      error.value = messageOf(reason)
      notFound.value = reason instanceof ApiError && reason.status === 404
    } finally {
      if (call === latest) loading.value = false
    }
  }

  return { loading, error, notFound, run }
}
