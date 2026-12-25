<script setup lang="ts">
import { computed, onMounted } from 'vue'
import GithubActivity from '@/components/articles/GithubActivity.vue'
import AppIcon from '@/components/common/AppIcon.vue'
import ExternalLink from '@/components/common/ExternalLink.vue'
import LoadState from '@/components/common/LoadState.vue'
import NewsletterForm from '@/components/common/NewsletterForm.vue'
import { useLoader } from '@/composables/useLoader'
import { useProfileStore } from '@/stores/profile'
import { shortMonth } from '@/utils/format'

const store = useProfileStore()
const profile = computed(() => store.profile)
const { loading, error, run } = useLoader()

const load = () => run(store.load, () => {})
onMounted(load)
</script>

<template>
  <LoadState v-if="!profile" :loading="loading" :error="error" @retry="load" />
  <article v-else class="flex flex-col gap-section">
    <section aria-labelledby="profile-heading" class="section">
      <div class="flex flex-col gap-gutter-lg sm:flex-row sm:items-center">
        <img
          v-if="profile.portrait_url"
          :src="profile.portrait_url"
          :alt="`Portrait of ${profile.name}`"
          class="h-20 w-20 shrink-0 rounded-md border border-outline-variant object-cover"
        />
        <div class="flex flex-col gap-gutter-xs">
          <span class="eyebrow">{{ profile.role }}</span>
          <h1 id="profile-heading" class="display">{{ profile.name }}</h1>
        </div>
      </div>
      <div class="flex flex-wrap items-center gap-x-gutter-md gap-y-gutter-xs text-label-md text-on-surface-variant">
        <template v-if="profile.affiliation">
          <span>{{ profile.affiliation }}</span>
          <span aria-hidden="true">·</span>
        </template>
        <span>Updated {{ shortMonth(profile.updated_at) }}</span>
      </div>
      <div class="flex flex-wrap items-center gap-x-gutter-lg gap-y-gutter-sm text-body-sm text-primary">
        <a
          v-if="profile.phone"
          :href="`tel:${profile.phone.replace(/[^+\d]/g, '')}`"
          class="inline-flex items-center gap-gutter-xs tabular-nums hover:underline"
        >
          <AppIcon name="call" />{{ profile.phone }}
        </a>
        <a
          v-if="profile.email"
          :href="`mailto:${profile.email}`"
          class="inline-flex items-center gap-gutter-xs hover:underline"
        >
          <AppIcon name="mail" />{{ profile.email }}
        </a>
        <ExternalLink v-for="link in profile.links" :key="link.url" :href="link.url" class="hover:underline">
          {{ link.label }}
        </ExternalLink>
      </div>
      <p v-if="profile.summary" class="reading-lg whitespace-pre-line">{{ profile.summary }}</p>
    </section>

    <section v-if="profile.experience.length" aria-labelledby="experience-heading" class="section">
      <h2 id="experience-heading" class="text-headline-lg">Experience</h2>
      <article v-for="(item, i) in profile.experience" :key="i" class="card flex flex-col gap-gutter-md">
        <header class="flex flex-col justify-between gap-gutter-xs sm:flex-row sm:items-baseline">
          <h3 class="text-title-lg">{{ item.title }}</h3>
          <span class="text-label-md text-on-surface-variant">{{ item.duration }}</span>
        </header>
        <p v-if="item.summary" class="reading whitespace-pre-line">{{ item.summary }}</p>
      </article>
    </section>

    <section v-if="profile.projects.length" aria-labelledby="projects-heading" class="section">
      <div class="flex flex-col gap-gutter-xs">
        <h2 id="projects-heading" class="text-headline-lg">
          {{ profile.projects.length === 1 ? 'Selected Project' : 'Selected Projects' }}
        </h2>
        <p v-if="profile.projects_intro" class="muted">{{ profile.projects_intro }}</p>
      </div>
      <article v-for="(project, i) in profile.projects" :key="i" class="card flex flex-col gap-gutter-lg">
        <header class="flex flex-wrap items-center justify-between gap-gutter-sm">
          <h3 class="text-headline-md">{{ project.title }}</h3>
          <span v-if="project.role" class="eyebrow">Role: {{ project.role }}</span>
        </header>
        <figure v-if="project.image_url" class="flex flex-col gap-gutter-sm">
          <img
            :src="project.image_url"
            :alt="project.image_caption || project.title"
            loading="lazy"
            class="h-64 w-full rounded border border-outline-variant object-cover sm:h-72"
          />
          <figcaption v-if="project.image_caption" class="muted">{{ project.image_caption }}</figcaption>
        </figure>
        <p v-if="project.description" class="reading whitespace-pre-line">{{ project.description }}</p>
        <div
          v-if="project.tech.length || project.repo_url"
          class="flex flex-wrap items-center justify-between gap-gutter-md border-t border-outline-variant/60 pt-gutter-md"
        >
          <ul class="flex flex-wrap items-center gap-gutter-sm" aria-label="Technologies">
            <li v-for="tech in project.tech" :key="tech" class="chip !bg-surface-lowest">{{ tech }}</li>
          </ul>
          <ExternalLink v-if="project.repo_url" :href="project.repo_url" class="link">View on GitHub</ExternalLink>
        </div>
      </article>
    </section>

    <section
      v-if="profile.skills.length || profile.soft_skills.length || profile.education.length"
      aria-labelledby="skills-heading"
      class="section !gap-gutter-xl"
    >
      <h2 id="skills-heading" class="text-headline-lg">Skills &amp; Education</h2>
      <div class="grid grid-cols-1 gap-gutter-xl md:grid-cols-2">
        <div v-if="profile.skills.length" class="flex flex-col gap-gutter-md">
          <h3 class="text-title-lg">Technical Skills</h3>
          <dl class="flex flex-col gap-gutter-md">
            <div v-for="group in profile.skills" :key="group.name" class="flex flex-col gap-gutter-xs">
              <dt class="text-label-md text-on-surface-variant">{{ group.name }}</dt>
              <dd class="reading">{{ group.items.join(', ') }}</dd>
            </div>
          </dl>
        </div>
        <div class="flex flex-col gap-gutter-lg">
          <div v-if="profile.soft_skills.length" class="flex flex-col gap-gutter-md">
            <h3 class="text-title-lg">Soft Skills</h3>
            <ul class="flex list-inside list-disc flex-col gap-gutter-xs">
              <li v-for="skill in profile.soft_skills" :key="skill" class="reading">{{ skill }}</li>
            </ul>
          </div>
          <div
            v-if="profile.education.length"
            class="flex flex-col gap-gutter-sm border-t border-outline-variant pt-gutter-md"
          >
            <h3 class="text-title-lg">Education</h3>
            <div v-for="(item, i) in profile.education" :key="i" class="flex flex-col gap-gutter-xs">
              <p class="text-title-md">{{ item.degree }}</p>
              <p class="muted">{{ [item.institution, item.status].filter(Boolean).join(' · ') }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <GithubActivity />
    <NewsletterForm source="About Page" />
  </article>
</template>
