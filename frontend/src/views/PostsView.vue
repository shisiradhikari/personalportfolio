<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getCategories, listArticles } from '@/api/public'
import LoadState from '@/components/common/LoadState.vue'
import NewsletterForm from '@/components/common/NewsletterForm.vue'
import SearchField from '@/components/common/SearchField.vue'
import { useDebounced } from '@/composables/useDebounced'
import { useLoader } from '@/composables/useLoader'
import type { ArticleSummary, CategoryWithCount } from '@/types/api'
import { longMonth } from '@/utils/format'

const route = useRoute()
const router = useRouter()
const { loading, error, run } = useLoader()

const search = ref('')
const debouncedSearch = useDebounced(search)
const category = ref('')
const tag = computed(() => (typeof route.query.tag === 'string' ? route.query.tag : ''))

const posts = ref<ArticleSummary[]>([])
const total = ref(0)
const page = ref(1)
const loadedOnce = ref(false)
const categories = ref<CategoryWithCount[]>([])
const allCount = computed(() => categories.value.reduce((sum, c) => sum + c.published_count, 0))
const visibleCategories = computed(() => categories.value.filter((c) => c.published_count > 0))

function load(nextPage = 1) {
  return run(
    () =>
      listArticles({ q: debouncedSearch.value.trim(), category: category.value, tag: tag.value, page: nextPage }),
    (result) => {
      posts.value = nextPage === 1 ? result.items : [...posts.value, ...result.items]
      total.value = result.total
      page.value = nextPage
      loadedOnce.value = true
    },
  )
}

watch([debouncedSearch, category, tag], () => load())
onMounted(async () => {
  void load()
  // Without categories the list still works, just without the filter row.
  categories.value = await getCategories().catch(() => [])
})
</script>

<template>
  <div class="flex flex-col gap-section">
    <section aria-labelledby="posts-heading" class="section">
      <div class="flex flex-col gap-gutter-xs">
        <span class="eyebrow">Technical Writing &amp; Research Archive</span>
        <h1 id="posts-heading" class="display">Posts &amp; Notes</h1>
      </div>
      <p class="reading-lg">
        Field notes on Retrieval-Augmented Generation, generative AI system implementation, and research at the
        intersection of AI, networking, and cybersecurity.
      </p>
      <div class="flex flex-col gap-gutter-md">
        <SearchField v-model="search" label="Search posts" placeholder="Search posts by title or topic..." class="max-w-md" />
        <div
          v-if="visibleCategories.length"
          class="flex flex-wrap items-center gap-gutter-sm"
          role="group"
          aria-label="Filter posts by category"
        >
          <button type="button" class="filter" :aria-pressed="category === ''" @click="category = ''">
            All Posts ({{ allCount }})
          </button>
          <button
            v-for="item in visibleCategories"
            :key="item.slug"
            type="button"
            class="filter"
            :aria-pressed="category === item.slug"
            @click="category = item.slug"
          >
            {{ item.name }}
          </button>
        </div>
        <p v-if="tag" class="muted">
          Showing posts tagged “{{ tag }}”.
          <button type="button" class="link" @click="router.replace({ name: 'posts' })">Clear tag</button>
        </p>
      </div>
    </section>

    <section aria-label="Published posts" class="flex flex-col gap-gutter-xl" :aria-busy="loading">
      <article
        v-for="post in posts"
        :key="post.id"
        class="flex flex-col gap-gutter-sm border-b border-outline-variant pb-gutter-xl"
      >
        <div class="flex flex-wrap items-center gap-x-gutter-md gap-y-gutter-xs text-label-md text-on-surface-variant">
          <span class="text-secondary">{{ post.category?.name }}</span>
          <span aria-hidden="true">·</span>
          <time :datetime="post.published_at ?? undefined">{{ longMonth(post.published_at) }}</time>
          <span aria-hidden="true">·</span>
          <span>{{ post.reading_minutes }} min read</span>
        </div>
        <h2 class="text-balance break-words text-headline-lg">
          <RouterLink :to="{ name: 'post', params: { slug: post.slug } }" class="rounded-sm hover:text-primary">
            {{ post.title }}
          </RouterLink>
        </h2>
        <p class="reading">{{ post.description }}</p>
        <div class="flex flex-wrap items-center justify-between gap-gutter-md pt-gutter-xs">
          <ul class="flex flex-wrap items-center gap-gutter-sm" aria-label="Tags">
            <li v-for="item in post.tags" :key="item" class="chip">{{ item }}</li>
          </ul>
          <RouterLink
            :to="{ name: 'post', params: { slug: post.slug } }"
            class="link"
            :aria-label="`Read article: ${post.title}`"
          >
            Read article →
          </RouterLink>
        </div>
      </article>
      <LoadState :loading="loading && !loadedOnce" :error="error" @retry="load()" />
      <p v-if="loadedOnce && !error && !posts.length" role="status" class="muted">
        No posts match your current search or topic filter.
      </p>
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

    <NewsletterForm source="Posts Archive" />
  </div>
</template>
