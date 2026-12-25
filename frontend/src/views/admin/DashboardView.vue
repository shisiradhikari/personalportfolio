<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { deleteArticle, getDashboard, listAllArticles, setPublished } from '@/api/admin'
import { messageOf } from '@/api/client'
import AppIcon from '@/components/common/AppIcon.vue'
import LoadState from '@/components/common/LoadState.vue'
import SearchField from '@/components/common/SearchField.vue'
import { useDebounced } from '@/composables/useDebounced'
import { useLoader } from '@/composables/useLoader'
import AdminLayout from '@/layouts/AdminLayout.vue'
import type { ArticleSummary, Dashboard, Status } from '@/types/api'
import { shortMonth } from '@/utils/format'

const { loading, error, run } = useLoader()
const stats = ref<Dashboard | null>(null)
const posts = ref<ArticleSummary[]>([])
const total = ref(0)
const page = ref(1)
const loadedOnce = ref(false)
const status = ref<Status | ''>('')
const search = ref('')
const debouncedSearch = useDebounced(search)
const busyId = ref('')
const actionError = ref('')

const metrics = computed(() => {
  const s = stats.value
  if (!s) return []
  return [
    { label: 'Published Posts', value: s.published_posts, note: `+${s.published_this_month} this month` },
    { label: 'Featured Projects', value: s.projects, note: s.first_project ?? 'None yet' },
    { label: 'Subscribers', value: s.subscribers, note: `+${s.subscribers_this_month} this month` },
    { label: 'Drafts', value: s.draft_posts, note: 'Not visible to readers' },
  ]
})
const filters = computed(() => {
  const s = stats.value
  return [
    { value: '' as const, label: s ? `All (${s.published_posts + s.draft_posts})` : 'All' },
    { value: 'published' as const, label: 'Published' },
    { value: 'draft' as const, label: 'Drafts' },
  ]
})

function load(nextPage = 1) {
  return run(
    () =>
      Promise.all([
        listAllArticles({ q: debouncedSearch.value.trim(), status: status.value, page: nextPage }),
        getDashboard(),
      ]),
    ([result, dashboard]) => {
      posts.value = nextPage === 1 ? result.items : [...posts.value, ...result.items]
      total.value = result.total
      page.value = nextPage
      stats.value = dashboard
      loadedOnce.value = true
    },
  )
}
watch([debouncedSearch, status], () => load())
onMounted(() => load())

function badge(post: ArticleSummary) {
  if (post.status === 'draft') return 'Draft'
  return post.published_at && new Date(post.published_at) > new Date() ? 'Scheduled' : 'Published'
}

async function act(post: ArticleSummary, action: () => Promise<unknown>) {
  busyId.value = post.id
  actionError.value = ''
  try {
    await action()
    await load()
  } catch (reason) {
    actionError.value = `${post.title}: ${messageOf(reason)}`
  } finally {
    busyId.value = ''
  }
}

function remove(post: ArticleSummary) {
  if (window.confirm(`Delete “${post.title}” permanently?`)) void act(post, () => deleteArticle(post.id))
}
</script>

<template>
  <AdminLayout footer="Minimalist Portfolio CMS">
    <template #actions>
      <RouterLink to="/" class="btn-secondary">View Public Site</RouterLink>
    </template>

    <section aria-label="Portfolio overview" class="grid grid-cols-1 gap-gutter-md sm:grid-cols-2 lg:grid-cols-4">
      <div v-for="metric in metrics" :key="metric.label" class="card flex flex-col gap-gutter-xs">
        <span class="text-label-md text-on-surface-variant">{{ metric.label }}</span>
        <span class="text-headline-lg tabular-nums">{{ metric.value }}</span>
        <span class="muted">{{ metric.note }}</span>
      </div>
    </section>

    <section aria-labelledby="posts-heading" class="flex flex-col gap-gutter-lg">
      <div class="flex flex-col justify-between gap-gutter-md sm:flex-row sm:items-center">
        <div class="flex flex-col gap-gutter-xs">
          <h1 id="posts-heading" class="text-headline-lg">Manage Posts</h1>
          <p class="muted">Draft, publish, and organize articles shown on your public Posts archive.</p>
        </div>
        <RouterLink to="/admin/posts/new" class="btn-primary"><AppIcon name="add" />New Post</RouterLink>
      </div>
      <div class="flex flex-col justify-between gap-gutter-md sm:flex-row sm:items-center">
        <div class="flex flex-wrap items-center gap-gutter-sm" role="group" aria-label="Filter by status">
          <button
            v-for="filter in filters"
            :key="filter.value"
            type="button"
            class="filter"
            :aria-pressed="status === filter.value"
            @click="status = filter.value"
          >
            {{ filter.label }}
          </button>
        </div>
        <SearchField v-model="search" label="Filter posts" placeholder="Filter posts..." class="w-full sm:w-64" />
      </div>
      <p v-if="actionError" role="alert" class="status-banner is-error">{{ actionError }}</p>
      <LoadState :loading="loading && !loadedOnce" :error="error" @retry="load()" />
      <div v-if="loadedOnce" class="overflow-x-auto rounded-md border border-outline-variant bg-surface-lowest">
        <table class="w-full border-collapse text-left">
          <thead class="border-b border-outline-variant bg-surface-low text-label-md text-on-surface-variant">
            <tr>
              <th scope="col" class="px-gutter-lg py-gutter-sm">Title</th>
              <th scope="col" class="px-gutter-md py-gutter-sm">Category</th>
              <th scope="col" class="px-gutter-md py-gutter-sm">Date</th>
              <th scope="col" class="px-gutter-md py-gutter-sm">Status</th>
              <th scope="col" class="px-gutter-lg py-gutter-sm text-right">Action</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-outline-variant">
            <tr v-for="post in posts" :key="post.id" class="hover:bg-surface-low/60">
              <td class="px-gutter-lg py-gutter-md text-title-md">
                <RouterLink
                  :to="{ name: 'admin-edit-post', params: { id: post.id } }"
                  class="rounded-sm hover:text-primary hover:underline"
                >
                  {{ post.title }}
                </RouterLink>
              </td>
              <td class="px-gutter-md py-gutter-md text-label-sm text-secondary">{{ post.category?.name ?? '—' }}</td>
              <td class="whitespace-nowrap px-gutter-md py-gutter-md text-body-sm text-on-surface-variant">
                {{ shortMonth(post.published_at) || '—' }}
              </td>
              <td class="px-gutter-md py-gutter-md">
                <span
                  class="rounded-sm px-gutter-sm py-gutter-xs text-label-sm"
                  :class="
                    post.status === 'published'
                      ? 'bg-primary/10 text-primary'
                      : 'bg-surface-high text-on-surface-variant'
                  "
                  >{{ badge(post) }}</span
                >
              </td>
              <td class="px-gutter-lg py-gutter-md">
                <div class="flex items-center justify-end gap-gutter-md">
                  <button
                    type="button"
                    class="link"
                    :disabled="busyId === post.id"
                    :aria-label="`${post.status === 'published' ? 'Unpublish' : 'Publish'}: ${post.title}`"
                    @click="act(post, () => setPublished(post.id, post.status === 'draft'))"
                  >
                    {{ post.status === 'published' ? 'Unpublish' : 'Publish' }}
                  </button>
                  <button
                    type="button"
                    class="btn-remove"
                    title="Delete post"
                    :aria-label="`Delete: ${post.title}`"
                    :disabled="busyId === post.id"
                    @click="remove(post)"
                  >
                    <AppIcon name="delete" />
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="!posts.length">
              <td colspan="5" class="muted px-gutter-lg py-gutter-lg">No posts match this filter.</td>
            </tr>
          </tbody>
        </table>
      </div>
      <button
        v-if="posts.length < total"
        type="button"
        class="btn-secondary self-center"
        :disabled="loading"
        @click="load(page + 1)"
      >
        Load more posts
      </button>
    </section>
  </AdminLayout>
</template>
