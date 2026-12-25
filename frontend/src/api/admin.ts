import type {
  Article,
  ArticleInput,
  ArticleSummary,
  Dashboard,
  Page,
  Profile,
  ProfileInput,
  Session,
  Status,
  Subscriber,
} from '@/types/api'
import { request } from './client'

export const login = (email: string, password: string) =>
  request<Session>('/auth/login', { method: 'POST', body: { email, password } })
export const logout = () => request<void>('/auth/logout', { method: 'POST' })

export const getDashboard = () => request<Dashboard>('/admin/dashboard')

export const listAllArticles = (query: { q?: string; status?: Status | ''; page?: number }) =>
  request<Page<ArticleSummary>>('/admin/articles', { query })
export const getArticleById = (id: string) => request<Article>(`/admin/articles/${id}`)
export const createArticle = (body: ArticleInput) =>
  request<Article>('/admin/articles', { method: 'POST', body })
export const updateArticle = (id: string, body: Partial<ArticleInput>) =>
  request<Article>(`/admin/articles/${id}`, { method: 'PATCH', body })
export const setPublished = (id: string, published: boolean) =>
  request<Article>(`/admin/articles/${id}/${published ? 'publish' : 'unpublish'}`, {
    method: 'POST',
  })
export const deleteArticle = (id: string) =>
  request<void>(`/admin/articles/${id}`, { method: 'DELETE' })

export const saveProfile = (body: ProfileInput) =>
  request<Profile>('/admin/profile', { method: 'PUT', body })

export const listSubscribers = () => request<Subscriber[]>('/admin/subscribers')
export const deleteSubscriber = (id: string) =>
  request<void>(`/admin/subscribers/${id}`, { method: 'DELETE' })

export function uploadImage(file: File) {
  const body = new FormData()
  body.append('file', file)
  return request<{ url: string }>('/admin/media', { method: 'POST', body })
}
