<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { saveProfile } from '@/api/admin'
import { messageOf } from '@/api/client'
import { getProfile } from '@/api/public'
import ImageUpload from '@/components/admin/ImageUpload.vue'
import RepeatableSection from '@/components/admin/RepeatableSection.vue'
import LoadState from '@/components/common/LoadState.vue'
import { useLoader } from '@/composables/useLoader'
import { useUnsavedGuard } from '@/composables/useUnsavedGuard'
import AdminLayout from '@/layouts/AdminLayout.vue'
import { useProfileStore } from '@/stores/profile'
import type { Profile } from '@/types/api'
import { fromForm, toForm, type ProfileForm } from '@/utils/profileForm'

const store = useProfileStore()
const { loading, error, run } = useLoader()
const form = ref<ProfileForm | null>(null)
const saved = ref('')
const saving = ref(false)
const message = ref('')
const failed = ref(false)

const dirty = computed(() => form.value !== null && JSON.stringify(form.value) !== saved.value)
useUnsavedGuard(() => dirty.value)

function show(profile: Profile) {
  form.value = toForm(profile)
  saved.value = JSON.stringify(form.value)
}
// Always read the latest version, not the copy cached for the public pages.
const load = () => run(getProfile, show)
onMounted(load)

async function save() {
  if (!form.value) return
  saving.value = true
  try {
    const profile = await saveProfile(fromForm(form.value))
    store.profile = profile
    show(profile)
    failed.value = false
    message.value = 'Profile and projects saved.'
  } catch (reason) {
    failed.value = true
    message.value = messageOf(reason)
  } finally {
    saving.value = false
  }
}

function discard() {
  if (!window.confirm('Discard your unsaved changes?')) return
  form.value = JSON.parse(saved.value)
  message.value = ''
}
</script>

<template>
  <AdminLayout footer="Profile & Projects" back="Profile & Projects" narrow>
    <template #actions>
      <RouterLink to="/" class="btn-secondary">Preview About Page</RouterLink>
    </template>

    <div class="flex flex-col gap-gutter-xs border-b border-outline-variant pb-gutter-lg">
      <span class="eyebrow">Public Portfolio Content</span>
      <h1 class="text-headline-lg">Edit Profile, Experience &amp; Projects</h1>
      <p class="muted">Everything here is shown on the About page. Empty fields are hidden.</p>
    </div>
    <LoadState v-if="!form" :loading="loading" :error="error" @retry="load" />

    <form v-else class="flex flex-col gap-gutter-xl" @submit.prevent="save">
      <section class="card flex flex-col gap-gutter-md" aria-label="Identity and summary">
        <h2 class="text-title-lg">Identity &amp; Summary</h2>
        <div class="flex flex-wrap items-center gap-gutter-md border-b border-outline-variant pb-gutter-md">
          <img
            v-if="form.portrait_url"
            :src="form.portrait_url"
            alt="Current portrait"
            class="h-16 w-16 shrink-0 rounded-md border border-outline-variant object-cover"
          />
          <div class="flex flex-1 flex-col gap-gutter-xs">
            <span class="text-label-md">Profile Portrait</span>
            <span class="muted">Displayed beside the main heading on the About page.</span>
          </div>
          <ImageUpload label="Change portrait" @uploaded="form.portrait_url = $event" />
        </div>
        <div class="grid grid-cols-1 gap-gutter-md sm:grid-cols-2">
          <label class="field-label">Full Name<input v-model="form.name" required maxlength="200" class="field" /></label>
          <label class="field-label">Role Eyebrow<input v-model="form.role" maxlength="200" class="field" /></label>
        </div>
        <label class="field-label">Affiliation<input v-model="form.affiliation" maxlength="200" class="field" /></label>
        <label class="field-label">
          Professional Summary
          <textarea v-model="form.summary" rows="4" maxlength="2000" class="field font-body !text-body-md" />
        </label>
      </section>

      <RepeatableSection
        v-model="form.links"
        title="Contact & Links"
        add-label="Add Link"
        item-label="Link"
        :unit="['link', 'links']"
        :create="() => ({ label: '', url: '' })"
      >
        <template #intro>
          <div class="grid grid-cols-1 gap-gutter-md border-b border-outline-variant pb-gutter-md sm:grid-cols-2">
            <label class="field-label">
              Phone (public)<input v-model="form.phone" type="tel" maxlength="200" class="field" />
            </label>
            <label class="field-label">Email (public)<input v-model="form.email" type="email" class="field" /></label>
          </div>
        </template>
        <template #default="{ item }">
          <div class="grid grid-cols-1 gap-gutter-sm sm:grid-cols-[180px_1fr]">
            <label class="field-label">
              Platform / Label<input v-model="item.label" required maxlength="200" placeholder="e.g. Scholar" class="field" />
            </label>
            <label class="field-label">
              URL<input v-model="item.url" type="url" required placeholder="https://..." class="field" />
            </label>
          </div>
        </template>
      </RepeatableSection>

      <RepeatableSection
        v-model="form.experience"
        title="Experience"
        add-label="Add Experience"
        item-label="Experience"
        :unit="['entry', 'entries']"
        :create="() => ({ title: '', duration: '', summary: '' })"
      >
        <template #default="{ item }">
          <div class="grid grid-cols-1 gap-gutter-md sm:grid-cols-2">
            <label class="field-label">
              Organization &amp; Role<input v-model="item.title" required maxlength="200" class="field" />
            </label>
            <label class="field-label">Duration<input v-model="item.duration" maxlength="200" class="field" /></label>
          </div>
          <label class="field-label">
            Summary<textarea v-model="item.summary" rows="2" maxlength="2000" class="field font-body !text-body-md" />
          </label>
        </template>
      </RepeatableSection>

      <RepeatableSection
        v-model="form.education"
        title="Education"
        add-label="Add Education"
        item-label="Education"
        :unit="['entry', 'entries']"
        :create="() => ({ degree: '', institution: '', status: '' })"
      >
        <template #default="{ item }">
          <label class="field-label">
            Degree / Program<input v-model="item.degree" required maxlength="200" class="field" />
          </label>
          <div class="grid grid-cols-1 gap-gutter-md sm:grid-cols-2">
            <label class="field-label">Institution<input v-model="item.institution" maxlength="200" class="field" /></label>
            <label class="field-label">Status / Dates<input v-model="item.status" maxlength="200" class="field" /></label>
          </div>
        </template>
      </RepeatableSection>

      <RepeatableSection
        v-model="form.projects"
        title="Featured Projects"
        add-label="Add Project"
        item-label="Project"
        :unit="['project', 'projects']"
        :create="
          () => ({ title: '', role: '', tech: '', repo_url: '', description: '', image_url: '', image_caption: '' })
        "
      >
        <template #intro>
          <label class="field-label">
            Section introduction<input v-model="form.projects_intro" maxlength="200" class="field" />
          </label>
        </template>
        <template #default="{ item }">
          <div class="grid grid-cols-1 gap-gutter-md sm:grid-cols-2">
            <label class="field-label">
              Project Title<input v-model="item.title" required maxlength="200" class="field" />
            </label>
            <label class="field-label">Role<input v-model="item.role" maxlength="200" class="field" /></label>
            <label class="field-label">
              Tools / Tech (comma-separated)<input v-model="item.tech" class="field" />
            </label>
            <label class="field-label">
              GitHub Repository URL<input v-model="item.repo_url" type="url" placeholder="https://..." class="field" />
            </label>
          </div>
          <label class="field-label">
            Project Description
            <textarea v-model="item.description" rows="3" maxlength="2000" class="field font-body !text-body-md" />
          </label>
          <div class="flex flex-wrap items-center gap-gutter-md">
            <img
              v-if="item.image_url"
              :src="item.image_url"
              alt="Current project image"
              class="h-16 w-28 rounded border border-outline-variant object-cover"
            />
            <ImageUpload :label="item.image_url ? 'Change image' : 'Add image'" @uploaded="item.image_url = $event" />
            <button v-if="item.image_url" type="button" class="link" @click="item.image_url = ''">Remove image</button>
          </div>
          <label v-if="item.image_url" class="field-label">
            Image Caption<input v-model="item.image_caption" maxlength="200" class="field" />
          </label>
        </template>
      </RepeatableSection>

      <RepeatableSection
        v-model="form.skills"
        title="Technical Skills"
        add-label="Add Group"
        item-label="Skill group"
        :unit="['group', 'groups']"
        :create="() => ({ name: '', items: '' })"
      >
        <template #default="{ item }">
          <div class="grid grid-cols-1 gap-gutter-md sm:grid-cols-[180px_1fr]">
            <label class="field-label">Group<input v-model="item.name" required maxlength="200" class="field" /></label>
            <label class="field-label">Skills (comma-separated)<input v-model="item.items" class="field" /></label>
          </div>
        </template>
      </RepeatableSection>

      <section class="card flex flex-col gap-gutter-md" aria-label="Soft skills">
        <label class="field-label">
          <span class="text-title-lg">Soft Skills</span>
          One per line
          <textarea v-model="form.soft_skills" rows="4" class="field" />
        </label>
      </section>

      <div class="flex flex-col gap-gutter-md border-t border-outline-variant pt-gutter-md">
        <p
          role="status"
          aria-live="polite"
          class="empty:hidden"
          :class="['status-banner', { 'is-error': failed }]"
        >{{ message }}</p>
        <div class="flex flex-wrap items-center justify-end gap-gutter-md">
          <span v-if="dirty" class="muted">Unsaved changes</span>
          <button type="button" class="btn-secondary !h-9" :disabled="!dirty || saving" @click="discard">
            Discard changes
          </button>
          <button type="submit" class="btn-primary" :disabled="!dirty || saving">
            {{ saving ? 'Saving…' : 'Save Profile & Projects' }}
          </button>
        </div>
      </div>
    </form>
  </AdminLayout>
</template>
