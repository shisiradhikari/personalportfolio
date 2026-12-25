<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { deleteSubscriber, listSubscribers } from '@/api/admin'
import { messageOf } from '@/api/client'
import AppIcon from '@/components/common/AppIcon.vue'
import LoadState from '@/components/common/LoadState.vue'
import { useLoader } from '@/composables/useLoader'
import AdminLayout from '@/layouts/AdminLayout.vue'
import type { Subscriber } from '@/types/api'
import { mediumDate } from '@/utils/format'

const { loading, error, run } = useLoader()
const subscribers = ref<Subscriber[] | null>(null)
const copyLabel = ref('Copy subscriber list')
const actionError = ref('')

const load = () => run(listSubscribers, (result) => (subscribers.value = result))
onMounted(load)

async function copy() {
  const emails = (subscribers.value ?? []).map((s) => s.email).join('\n')
  try {
    await navigator.clipboard.writeText(emails)
    copyLabel.value = 'Copied'
  } catch {
    copyLabel.value = 'Copy failed'
  }
  setTimeout(() => (copyLabel.value = 'Copy subscriber list'), 2200)
}

async function remove(subscriber: Subscriber) {
  if (!window.confirm(`Remove ${subscriber.email} from the list?`)) return
  actionError.value = ''
  try {
    await deleteSubscriber(subscriber.id)
    await load()
  } catch (reason) {
    actionError.value = messageOf(reason)
  }
}
</script>

<template>
  <AdminLayout footer="Subscribers">
    <div class="flex flex-col justify-between gap-gutter-md sm:flex-row sm:items-center">
      <div class="flex flex-col gap-gutter-xs">
        <h1 class="text-headline-lg">Newsletter Subscribers</h1>
        <p class="muted">Readers subscribed to your AI &amp; RAG research updates.</p>
      </div>
      <button type="button" class="btn-secondary" :disabled="!subscribers?.length" @click="copy">
        <AppIcon name="content_copy" /><span aria-live="polite">{{ copyLabel }}</span>
      </button>
    </div>
    <p v-if="actionError" role="alert" class="status-banner is-error">{{ actionError }}</p>
    <LoadState :loading="loading && !subscribers" :error="error" @retry="load" />
    <div v-if="subscribers" class="overflow-x-auto rounded-md border border-outline-variant bg-surface-lowest">
      <table class="w-full border-collapse text-left text-body-sm">
        <thead class="border-b border-outline-variant bg-surface-low text-label-md text-on-surface-variant">
          <tr>
            <th scope="col" class="px-gutter-lg py-gutter-sm">Email</th>
            <th scope="col" class="px-gutter-md py-gutter-sm">Joined</th>
            <th scope="col" class="px-gutter-md py-gutter-sm">Source</th>
            <th scope="col" class="px-gutter-lg py-gutter-sm text-right">Action</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-outline-variant">
          <tr v-for="subscriber in subscribers" :key="subscriber.id">
            <td class="px-gutter-lg py-gutter-md">{{ subscriber.email }}</td>
            <td class="whitespace-nowrap px-gutter-md py-gutter-md text-on-surface-variant">
              {{ mediumDate(subscriber.subscribed_at) }}
            </td>
            <td class="px-gutter-md py-gutter-md text-on-surface-variant">{{ subscriber.source }}</td>
            <td class="px-gutter-lg py-gutter-md text-right">
              <button
                type="button"
                class="btn-remove"
                title="Remove subscriber"
                :aria-label="`Remove ${subscriber.email}`"
                @click="remove(subscriber)"
              >
                <AppIcon name="delete" />
              </button>
            </td>
          </tr>
          <tr v-if="!subscribers.length">
            <td colspan="4" class="muted px-gutter-lg py-gutter-lg">No subscribers yet.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </AdminLayout>
</template>
