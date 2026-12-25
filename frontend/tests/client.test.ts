import { beforeEach, expect, it, vi } from 'vitest'
import { errorMessage, request, setAccessToken, setSessionExpiredHandler } from '@/api/client'

const reply = (status: number, body: unknown) => new Response(JSON.stringify(body), { status })
const fetchMock = vi.fn<typeof fetch>()

beforeEach(() => {
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
  setAccessToken('old')
})

it('refreshes once for parallel requests, then retries them', async () => {
  let refreshes = 0
  fetchMock.mockImplementation(async (url, init) => {
    if (String(url).endsWith('/auth/refresh')) {
      refreshes++
      return reply(200, { access_token: 'new', user: {} })
    }
    const auth = (init?.headers as Record<string, string>).Authorization
    return auth === 'Bearer new' ? reply(200, 'ok') : reply(401, { detail: 'Please sign in.' })
  })
  expect(await Promise.all([request('/a'), request('/b')])).toEqual(['ok', 'ok'])
  expect(refreshes).toBe(1)
})

it('reports an expired session when the refresh is refused', async () => {
  const expired = vi.fn()
  setSessionExpiredHandler(expired)
  fetchMock.mockImplementation(async () => reply(401, { detail: 'Please sign in.' }))
  await expect(request('/a')).rejects.toMatchObject({ status: 401 })
  expect(expired).toHaveBeenCalledOnce()
})

it('explains network and validation errors', async () => {
  fetchMock.mockRejectedValue(new TypeError('x'))
  await expect(request('/a')).rejects.toMatchObject({ status: 0 })
  const detail = [{ loc: ['body', 'links', 0, 'url'], msg: 'Bad URL' }]
  expect(errorMessage({ detail }, 422)).toBe('links #1 url: Bad URL')
})
