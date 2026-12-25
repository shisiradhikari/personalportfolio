import type {
  Article,
  ArticleSummary,
  CategoryWithCount,
  GithubActivity,
  Page,
  Profile,
  SubscribeSource,
} from '@/types/api'
import { request } from './client'

export const getProfile = () => request<Profile>('/profile')
export const getGithub = () => request<GithubActivity | null>('/github')
export const getCategories = () => request<CategoryWithCount[]>('/categories')

export const listArticles = (query: { q?: string; category?: string; tag?: string; page?: number }) =>
  request<Page<ArticleSummary>>('/articles', { query })
export const getArticle = (slug: string) => request<Article>(`/articles/${encodeURIComponent(slug)}`)
export const getRelated = (slug: string) =>
  request<ArticleSummary[]>(`/articles/${encodeURIComponent(slug)}/related`)

export const subscribe = (email: string, source: SubscribeSource) =>
  request<{ message: string }>('/newsletter/subscriptions', {
    method: 'POST',
    body: { email, source },
  })
