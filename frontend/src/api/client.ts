import type { Session } from '@/types/api'

const BASE = '/api/v1'

export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message)
  }
}

interface Options {
  method?: string
  body?: unknown
  query?: Record<string, string | number | null | undefined>
}

// Kept in memory only. The refresh token is an HttpOnly cookie that scripts cannot read.
let accessToken: string | null = null
let refreshing: Promise<Session> | null = null
let onSessionExpired = () => {}

export function setAccessToken(token: string | null) {
  accessToken = token
}

export function setSessionExpiredHandler(handler: () => void) {
  onSessionExpired = handler
}

/** One refresh at a time, shared by every request that is waiting for it. */
export function refreshSession(): Promise<Session> {
  refreshing ??= send<Session>('/auth/refresh', { method: 'POST' })
    .then((session) => {
      accessToken = session.access_token
      return session
    })
    .finally(() => {
      refreshing = null
    })
  return refreshing
}

export async function request<T>(path: string, options: Options = {}): Promise<T> {
  try {
    return await send<T>(path, options)
  } catch (error) {
    if (!(error instanceof ApiError) || error.status !== 401 || !accessToken) throw error
  }
  try {
    await refreshSession()
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      accessToken = null
      onSessionExpired()
    }
    throw error
  }
  return send<T>(path, options)
}

async function send<T>(path: string, { method = 'GET', body, query }: Options): Promise<T> {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== null && value !== undefined && value !== '') params.set(key, String(value))
  }
  const headers: Record<string, string> = {}
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`
  const isForm = body instanceof FormData
  if (body !== undefined && !isForm) headers['Content-Type'] = 'application/json'

  let response: Response
  try {
    response = await fetch(`${BASE}${path}${params.size ? `?${params}` : ''}`, {
      method,
      headers,
      body: isForm ? body : body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, 'Could not reach the server. Check your connection and try again.')
  }
  if (response.status === 204) return undefined as T
  const data = await response.json().catch(() => null)
  if (!response.ok) throw new ApiError(response.status, errorMessage(data, response.status))
  return data as T
}

/** FastAPI sends a string for our own errors and a list for validation errors. */
export function errorMessage(data: unknown, status: number): string {
  const detail = (data as { detail?: unknown } | null)?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length) {
    const { loc, msg } = detail[0] as { loc: (string | number)[]; msg: string }
    const field = loc
      .slice(1)
      .map((part) => (typeof part === 'number' ? `#${part + 1}` : part.replaceAll('_', ' ')))
      .join(' ')
    return field ? `${field}: ${msg}` : msg
  }
  if (status === 413) return 'The file is too large.'
  return 'Something went wrong. Please try again.'
}

export function messageOf(error: unknown): string {
  return error instanceof ApiError ? error.message : 'Something went wrong. Please try again.'
}
