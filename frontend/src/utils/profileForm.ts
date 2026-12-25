import type { Profile, ProfileInput } from '@/types/api'
import { splitList } from './format'

/** The profile as edited in the form: lists are comma-separated text and nothing is null. */
export interface ProfileForm {
  name: string
  role: string
  affiliation: string
  summary: string
  portrait_url: string
  phone: string
  email: string
  links: { label: string; url: string }[]
  experience: { title: string; duration: string; summary: string }[]
  education: { degree: string; institution: string; status: string }[]
  projects_intro: string
  projects: ProjectForm[]
  skills: { name: string; items: string }[]
  soft_skills: string
}

export interface ProjectForm {
  title: string
  role: string
  tech: string
  repo_url: string
  description: string
  image_url: string
  image_caption: string
}

export function toForm(profile: Profile): ProfileForm {
  const { updated_at: _, ...p } = structuredClone(profile)
  return {
    ...p,
    portrait_url: p.portrait_url ?? '',
    email: p.email ?? '',
    projects: p.projects.map((project) => ({
      ...project,
      tech: project.tech.join(', '),
      repo_url: project.repo_url ?? '',
      image_url: project.image_url ?? '',
    })),
    skills: p.skills.map((group) => ({ name: group.name, items: group.items.join(', ') })),
    soft_skills: p.soft_skills.join('\n'),
  }
}

export function fromForm(form: ProfileForm): ProfileInput {
  return {
    ...form,
    portrait_url: form.portrait_url || null,
    email: form.email.trim() || null,
    projects: form.projects.map((project) => ({
      ...project,
      tech: splitList(project.tech),
      repo_url: project.repo_url.trim() || null,
      image_url: project.image_url || null,
    })),
    skills: form.skills.map((group) => ({ name: group.name, items: splitList(group.items) })),
    // One per line, because these phrases may contain commas.
    soft_skills: form.soft_skills
      .split('\n')
      .map((line) => line.trim())
      .filter(Boolean),
  }
}
