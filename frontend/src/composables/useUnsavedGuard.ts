import { onBeforeUnmount, onMounted } from 'vue'
import { onBeforeRouteLeave } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

/** Ask before leaving a page that has unsaved changes. */
export function useUnsavedGuard(isDirty: () => boolean) {
  const auth = useAuthStore()
  const warn = (event: BeforeUnloadEvent) => {
    if (isDirty()) event.preventDefault()
  }
  onMounted(() => window.addEventListener('beforeunload', warn))
  onBeforeUnmount(() => window.removeEventListener('beforeunload', warn))
  onBeforeRouteLeave(
    () => !auth.user || !isDirty() || window.confirm('Leave without saving your changes?'),
  )
}
