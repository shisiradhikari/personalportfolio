export interface Page<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

export type Status = 'draft' | 'published'

export interface Category {
  name: string
  slug: string
}

export interface CategoryWithCount extends Category {
  published_count: number
}

export interface ArticleSummary {
  id: string
  slug: string
  title: string
  description: string
  category: Category | null
  tags: string[]
  status: Status
  published_at: string | null
  updated_at: string
  reading_minutes: number
}

export interface Article extends ArticleSummary {
  content: string
}

export interface ArticleInput {
  title: string
  description: string
  content: string
  category: string | null
  tags: string[]
  published_at: string | null
}

export interface ProfileInput {
  name: string
  role: string
  affiliation: string
  summary: string
  portrait_url: string | null
  phone: string
  email: string | null
  links: { label: string; url: string }[]
  experience: { title: string; duration: string; summary: string }[]
  education: { degree: string; institution: string; status: string }[]
  projects_intro: string
  projects: {
    title: string
    role: string
    tech: string[]
    repo_url: string | null
    description: string
    image_url: string | null
    image_caption: string
  }[]
  skills: { name: string; items: string[] }[]
  soft_skills: string[]
}

export interface Profile extends ProfileInput {
  updated_at: string
}

export interface GithubActivity {
  username: string
  year: number
  total_this_year: number
  days: { date: string; count: number; level: number }[]
  repositories: { name: string; url: string; description: string | null; language: string | null }[]
}

export type SubscribeSource = 'About Page' | 'Posts Archive' | 'Post Detail'

export interface Subscriber {
  id: string
  email: string
  source: string
  subscribed_at: string
}

export interface Dashboard {
  published_posts: number
  published_this_month: number
  draft_posts: number
  projects: number
  first_project: string | null
  subscribers: number
  subscribers_this_month: number
}

export interface User {
  email: string
  display_name: string
}

export interface Session {
  access_token: string
  user: User
}
