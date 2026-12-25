import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, expect, it, vi } from 'vitest'
import { subscribe } from '@/api/public'
import NewsletterForm from '@/components/common/NewsletterForm.vue'

vi.mock('@/api/public', () => ({ subscribe: vi.fn() }))
beforeEach(() => vi.mocked(subscribe).mockReset())

async function submit(email: string) {
  const form = mount(NewsletterForm, { props: { source: 'About Page' } })
  await form.find('input').setValue(email)
  await form.find('form').trigger('submit')
  await flushPromises()
  return form
}

it('rejects a bad address without calling the server', async () => {
  const form = await submit('nope')
  expect(subscribe).not.toHaveBeenCalled()
  expect(form.text()).toContain('valid email address')
})

it('shows the server answer and clears the field', async () => {
  vi.mocked(subscribe).mockResolvedValue({ message: 'Subscribed.' })
  const form = await submit('a@b.co')
  expect(subscribe).toHaveBeenCalledWith('a@b.co', 'About Page')
  expect(form.text()).toContain('Subscribed.')
  expect(form.find('input').element.value).toBe('')
})
