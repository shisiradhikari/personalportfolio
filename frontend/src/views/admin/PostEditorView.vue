<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { createArticle, getArticleById, setPublished, updateArticle } from '@/api/admin'
import { messageOf } from '@/api/client'
import { getCategories } from '@/api/public'
import ImageUpload from '@/components/admin/ImageUpload.vue'
import ArticleBody from '@/components/articles/ArticleBody.vue'
import LoadState from '@/components/common/LoadState.vue'
import { useLoader } from '@/composables/useLoader'
import { useUnsavedGuard } from '@/composables/useUnsavedGuard'
import AdminLayout from '@/layouts/AdminLayout.vue'
import type { Article, ArticleInput, CategoryWithCount } from '@/types/api'
import { countWords, fromDateInput, plural, readingMinutes, splitList, toDateInput } from '@/utils/format'
import { renderMarkdown } from '@/utils/markdown'

const props = defineProps<{ id?: string }>()
const router = useRouter()
const { loading, error, run } = useLoader()

const article = ref<Article | null>(null)
const categories = ref<CategoryWithCount[]>([])
const ready = ref(false)
const form = reactive({ title: '', description: '', content: '', category: '', tags: '', date: '' })
const saved = ref(JSON.stringify(form))
const mode = ref<'write' | 'preview'>('write')
const saving = ref(false)
const message = ref('')
const failed = ref(false)
const bodyInput = ref<HTMLTextAreaElement>()

const isPublished = computed(() => article.value?.status === 'published')
const dirty = computed(() => JSON.stringify(form) !== saved.value)
const preview = computed(() => (mode.value === 'preview' ? renderMarkdown(form.content).html : ''))
useUnsavedGuard(() => dirty.value)

function show(value: Article) {
  article.value = value
  Object.assign(form, {
    title: value.title,
    description: value.description,
    content: value.content,
    category: value.category?.slug ?? '',
    tags: value.tags.join(', '),
    date: toDateInput(value.published_at),
  })
  saved.value = JSON.stringify(form)
}

function load() {
  // After the first save the URL gains the id; the post is already on screen.
  if (props.id && props.id === article.value?.id) return
  return run(
    () => Promise.all([getCategories(), props.id ? getArticleById(props.id) : null]),
    ([list, existing]) => {
      categories.value = list
      if (existing) show(existing)
      ready.value = true
    },
  )
}
onMounted(load)
watch(() => props.id, load)

const input = (): ArticleInput => ({
  title: form.title,
  description: form.description,
  content: form.content,
  category: form.category || null,
  tags: splitList(form.tags),
  published_at: fromDateInput(form.date, article.value?.published_at ?? null),
})

async function save(publish: boolean) {
  if (!form.title.trim()) {
    failed.value = true
    message.value = 'Give the post a title first.'
    return
  }
  saving.value = true
  message.value = ''
  try {
    let result = article.value ? await updateArticle(article.value.id, input()) : await createArticle(input())
    show(result)
    if (!props.id) await router.replace({ name: 'admin-edit-post', params: { id: result.id } })
    if (publish) {
      result = await setPublished(result.id, true)
      show(result)
    }
    failed.value = false
    const scheduled = result.published_at && new Date(result.published_at) > new Date()
    if (result.status === 'draft') message.value = 'Draft saved.'
    else if (scheduled) message.value = 'Saved. The post appears on the site on its publish date.'
    else message.value = publish ? 'Post published to the Posts archive.' : 'Published post updated.'
  } catch (reason) {
    failed.value = true
    message.value = messageOf(reason)
  } finally {
    saving.value = false
  }
}

async function insertImage(url: string) {
  const at = bodyInput.value?.selectionStart ?? form.content.length
  const before = form.content.slice(0, at)
  const snippet = `${before && !before.endsWith('\n') ? '\n\n' : ''}![Describe the image](${url} "Caption")\n\n`
  form.content = before + snippet + form.content.slice(at)
  await nextTick()
  bodyInput.value?.focus()
  bodyInput.value?.setSelectionRange(at + snippet.length, at + snippet.length)
}
</script>

<template>
  <AdminLayout footer="Post Composer" :back="article ? 'Edit Post' : 'New Post'" narrow>
    <template #status>
      <span class="chip !text-on-surface-variant">
        {{ isPublished ? 'Published' : 'Draft' }}{{ dirty ? ' · Unsaved' : '' }}
      </span>
    </template>
    <template #actions>
      <template v-if="ready">
        <button v-if="isPublished" type="button" class="btn-primary h-8" :disabled="saving || !dirty" @click="save(false)">
          Update Post
        </button>
        <template v-else>
          <button type="button" class="btn-secondary" :disabled="saving || !dirty" @click="save(false)">Save Draft</button>
          <button type="button" class="btn-primary h-8" :disabled="saving" @click="save(true)">Publish Post</button>
        </template>
      </template>
    </template>

    <LoadState v-if="!ready" :loading="loading" :error="error" @retry="load" />
    <template v-else>
      <h1 class="sr-only">{{ article ? 'Edit post' : 'New post' }}</h1>
      <p
        role="status"
        aria-live="polite"
        class="empty:hidden"
        :class="['status-banner', { 'is-error': failed }]"
      >{{ message }}</p>

      <section aria-label="Post metadata" class="card flex flex-col gap-gutter-md">
        <div class="grid grid-cols-1 gap-gutter-md sm:grid-cols-3">
          <label class="field-label">
            Category
            <select v-model="form.category" class="field">
              <option value="">Choose a category</option>
              <option v-for="item in categories" :key="item.slug" :value="item.slug">{{ item.name }}</option>
            </select>
          </label>
          <label class="field-label">
            Publish Date
            <input v-model="form.date" type="date" title="Leave empty to use the moment you publish" class="field" />
          </label>
          <label class="field-label">
            Tags (comma-separated)
            <input v-model="form.tags" placeholder="Python, LangChain" class="field" />
          </label>
        </div>
        <label class="field-label">
          Summary Excerpt
          <textarea v-model="form.description" rows="2" maxlength="400" class="field" />
        </label>
      </section>

      <section aria-label="Article" class="flex flex-col gap-gutter-md">
        <div class="flex flex-wrap items-center justify-between gap-gutter-md border-b border-outline-variant pb-gutter-sm">
          <div class="flex items-center gap-gutter-sm" role="group" aria-label="Editor mode">
            <button type="button" class="filter" :aria-pressed="mode === 'write'" @click="mode = 'write'">Write</button>
            <button type="button" class="filter" :aria-pressed="mode === 'preview'" @click="mode = 'preview'">
              Preview
            </button>
          </div>
          <div class="flex items-center gap-gutter-md text-label-md tabular-nums text-on-surface-variant">
            <span>{{ plural(countWords(form.content), 'word') }}</span>
            <span aria-hidden="true">·</span>
            <span>{{ readingMinutes(form.content) }} min read</span>
          </div>
        </div>

        <div v-show="mode === 'write'" class="flex flex-col gap-gutter-md">
          <input
            v-model="form.title"
            aria-label="Article title"
            maxlength="200"
            placeholder="Article title..."
            class="w-full border-0 border-b border-outline-variant bg-transparent px-0 py-gutter-sm text-headline-lg placeholder:text-on-surface-variant/50 focus:border-primary focus:ring-0"
          />
          <div class="flex flex-wrap items-center justify-between gap-gutter-sm">
            <ImageUpload label="Insert image" @uploaded="insertImage" />
            <span class="muted">Markdown: ## heading, **bold**, &gt; quote, ``` code</span>
          </div>
          <textarea
            ref="bodyInput"
            v-model="form.content"
            aria-label="Article body"
            rows="18"
            placeholder="Write your article in clean editorial prose..."
            class="field !rounded-md !p-gutter-lg font-body !text-body-lg"
          />
        </div>
        <article
          v-if="mode === 'preview'"
          class="flex flex-col gap-gutter-md rounded-md border border-outline-variant bg-surface-lowest p-gutter-xl"
        >
          <span class="eyebrow">{{ categories.find((c) => c.slug === form.category)?.name }}</span>
          <h2 class="text-balance text-headline-lg">{{ form.title || 'Untitled' }}</h2>
          <ArticleBody :html="preview" />
        </article>
      </section>
    </template>
  </AdminLayout>
</template>
