<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { getArticle, getRelated } from '@/api/public'
import ArticleBody from '@/components/articles/ArticleBody.vue'
import AppIcon from '@/components/common/AppIcon.vue'
import LoadState from '@/components/common/LoadState.vue'
import NewsletterForm from '@/components/common/NewsletterForm.vue'
import { useLoader } from '@/composables/useLoader'
import { setTitle } from '@/router'
import { useProfileStore } from '@/stores/profile'
import type { Article, ArticleSummary } from '@/types/api'
import { longDate } from '@/utils/format'
import { renderMarkdown } from '@/utils/markdown'
import NotFoundView from './NotFoundView.vue'

const props = defineProps<{ slug: string }>()

const store = useProfileStore()
const { loading, error, notFound, run } = useLoader()
const article = ref<Article | null>(null)
const related = ref<ArticleSummary[]>([])
const rendered = computed(() => renderMarkdown(article.value?.content ?? ''))
const copyLabel = ref('Copy link')

function load() {
  article.value = null
  related.value = []
  return run(
    async () => {
      const [post, others] = await Promise.all([getArticle(props.slug), getRelated(props.slug).catch(() => [])])
      return { post, others }
    },
    ({ post, others }) => {
      article.value = post
      related.value = others
      setTitle(post.title)
    },
  )
}
watch(() => props.slug, load, { immediate: true })
watch(notFound, (missing) => missing && setTitle('Page not found'))

async function copyLink() {
  try {
    await navigator.clipboard.writeText(location.origin + location.pathname)
    copyLabel.value = 'Link copied'
  } catch {
    // Browsers only allow clipboard access over HTTPS or on localhost.
    copyLabel.value = 'Copy failed'
  }
  setTimeout(() => (copyLabel.value = 'Copy link'), 2200)
}
</script>

<template>
  <NotFoundView v-if="notFound" />
  <LoadState v-else-if="!article" :loading="loading" :error="error" @retry="load" />
  <article v-else class="flex flex-col gap-gutter-xl">
    <header class="section">
      <RouterLink to="/posts" class="link-quiet inline-flex items-center gap-gutter-xs self-start">
        <AppIcon name="arrow_back" />Back to all posts
      </RouterLink>
      <div class="flex flex-col gap-gutter-sm">
        <span class="eyebrow">{{ article.category?.name }}</span>
        <h1 class="display break-words">{{ article.title }}</h1>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-gutter-md">
        <div class="flex items-center gap-gutter-sm">
          <img
            v-if="store.profile?.portrait_url"
            :src="store.profile.portrait_url"
            alt=""
            class="h-9 w-9 shrink-0 rounded-full border border-outline-variant object-cover"
          />
          <div class="flex flex-wrap items-center gap-x-gutter-sm gap-y-gutter-xs text-label-md text-on-surface-variant">
            <template v-if="store.profile">
              <span class="text-on-surface">{{ store.profile.name }}</span>
              <span aria-hidden="true">·</span>
            </template>
            <time :datetime="article.published_at ?? undefined">{{ longDate(article.published_at) }}</time>
            <span aria-hidden="true">·</span>
            <span>{{ article.reading_minutes }} min read</span>
          </div>
        </div>
        <button type="button" class="btn-secondary !bg-surface-low" @click="copyLink">
          <AppIcon :name="copyLabel === 'Link copied' ? 'check' : 'link'" />
          <span aria-live="polite">{{ copyLabel }}</span>
        </button>
      </div>
      <nav
        v-if="rendered.headings.length > 1"
        aria-label="Article sections"
        class="flex flex-wrap items-center gap-x-gutter-lg gap-y-gutter-xs rounded-sm border border-outline-variant bg-surface-low px-gutter-md py-gutter-sm text-label-sm"
      >
        <span class="text-on-surface-variant">In this note:</span>
        <a
          v-for="heading in rendered.headings"
          :key="heading.id"
          :href="`#${heading.id}`"
          class="text-primary hover:underline"
          >{{ heading.text }}</a
        >
      </nav>
    </header>

    <ArticleBody :html="rendered.html" />

    <section
      aria-label="Article tags"
      class="flex flex-wrap items-center justify-between gap-gutter-md border-t border-outline-variant pt-gutter-lg"
    >
      <div v-if="article.tags.length" class="flex flex-wrap items-center gap-gutter-sm">
        <span class="text-label-sm text-on-surface-variant">Topics:</span>
        <RouterLink
          v-for="tag in article.tags"
          :key="tag"
          :to="{ name: 'posts', query: { tag } }"
          class="chip hover:border-primary hover:text-primary"
        >
          {{ tag }}
        </RouterLink>
      </div>
      <RouterLink to="/posts" class="link">All posts →</RouterLink>
    </section>

    <section
      v-if="related.length"
      aria-labelledby="related-heading"
      class="flex flex-col gap-gutter-md border-t border-outline-variant pt-gutter-md"
    >
      <h2 id="related-heading" class="text-headline-md">Related Reading</h2>
      <div class="grid grid-cols-1 gap-gutter-md sm:grid-cols-2">
        <RouterLink
          v-for="post in related"
          :key="post.id"
          :to="{ name: 'post', params: { slug: post.slug } }"
          class="card group flex flex-col gap-gutter-xs transition-colors hover:border-primary"
        >
          <span class="eyebrow">{{ post.category?.name }} · {{ post.reading_minutes }} min read</span>
          <h3 class="text-title-lg group-hover:text-primary">{{ post.title }}</h3>
          <p class="muted">{{ post.description }}</p>
        </RouterLink>
      </div>
    </section>

    <NewsletterForm source="Post Detail" />
  </article>
</template>
