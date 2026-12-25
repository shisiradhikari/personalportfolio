<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { getGithub } from '@/api/public'
import ExternalLink from '@/components/common/ExternalLink.vue'
import type { GithubActivity } from '@/types/api'
import { plural, shortMonth } from '@/utils/format'

const LEVELS = [
  'bg-surface-high border border-outline-variant/50',
  'bg-primary/25',
  'bg-primary/50',
  'bg-primary/75',
  'bg-primary',
]

const activity = ref<GithubActivity | null>(null)

// An extra, so when GitHub is unavailable or not configured the section stays hidden.
onMounted(async () => {
  activity.value = await getGithub().catch(() => null)
})

const range = computed(() => {
  const days = activity.value?.days ?? []
  // Noon keeps the calendar date the same in every time zone from -12 to +11.
  const month = (date?: string) => (date ? shortMonth(`${date}T12:00:00`) : '')
  return `${month(days[0]?.date)} – ${month(days.at(-1)?.date)}`
})
</script>

<template>
  <section v-if="activity" aria-labelledby="github-heading" class="section">
    <div class="flex flex-col justify-between gap-gutter-sm sm:flex-row sm:items-center">
      <div class="flex flex-col gap-gutter-xs">
        <h2 id="github-heading" class="text-headline-lg">GitHub Contributions</h2>
        <p class="muted tabular-nums">
          {{ plural(activity.total_this_year, 'contribution') }} in {{ activity.year }} · @{{ activity.username }}
        </p>
      </div>
      <ExternalLink :href="`https://github.com/${activity.username}`" class="link">View GitHub profile</ExternalLink>
    </div>
    <div class="card flex flex-col gap-gutter-md">
      <div class="flex flex-wrap items-center justify-between gap-gutter-sm text-label-sm text-on-surface-variant">
        <span>{{ range }} activity</span>
        <div class="flex items-center gap-gutter-xs" aria-hidden="true">
          <span>Less</span>
          <span v-for="level in LEVELS" :key="level" class="h-3 w-3 rounded-sm" :class="level" />
          <span>More</span>
        </div>
      </div>
      <div class="overflow-x-auto pb-gutter-xs">
        <div
          role="img"
          :aria-label="`Daily GitHub contributions, ${range}`"
          class="grid w-max grid-flow-col grid-rows-7 gap-gutter-xs"
        >
          <span
            v-for="day in activity.days"
            :key="day.date"
            class="h-3 w-3 rounded-sm"
            :class="LEVELS[day.level]"
            :title="`${day.date}: ${plural(day.count, 'contribution')}`"
          />
        </div>
      </div>
      <div
        v-if="activity.repositories.length"
        class="grid grid-cols-1 gap-gutter-md border-t border-outline-variant pt-gutter-md sm:grid-cols-2"
      >
        <a
          v-for="repo in activity.repositories"
          :key="repo.url"
          :href="repo.url"
          target="_blank"
          rel="noopener noreferrer"
          class="group flex flex-col gap-gutter-xs rounded border border-outline-variant bg-surface-lowest p-gutter-md transition-colors hover:border-primary"
        >
          <span class="flex items-center justify-between gap-gutter-sm">
            <span class="break-words text-title-md group-hover:text-primary">{{ repo.name }}</span>
            <span class="text-label-sm text-on-surface-variant">{{ repo.language }}</span>
          </span>
          <span class="muted">{{ repo.description }}</span>
        </a>
      </div>
    </div>
  </section>
</template>
