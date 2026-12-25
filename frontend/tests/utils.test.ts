import { describe, expect, it } from 'vitest'
import { fromDateInput, plural, splitList, toDateInput } from '@/utils/format'
import { renderMarkdown } from '@/utils/markdown'
import { fromForm, toForm } from '@/utils/profileForm'
import type { Profile } from '@/types/api'

describe('renderMarkdown', () => {
  it('never outputs executable markup', () => {
    const { html } = renderMarkdown('<img src=x onerror=alert(1)>\n\n[a](javascript:alert(1))')
    const page = new DOMParser().parseFromString(html, 'text/html')
    expect(page.querySelector('img, script, a')).toBeNull()
  })

  it('gives headings unique ids and lists them', () => {
    const { html, headings } = renderMarkdown('# One\n\n## Two\n\n## Two\n\n### Deep')
    expect(headings.map((h) => h.id)).toEqual(['section-one', 'section-two', 'section-two-2'])
    expect(html).not.toContain('<h1')
    expect(html).toContain('id="section-deep"')
  })

  it('turns a lone image into a figure with a caption', () => {
    const { html } = renderMarkdown('![Alt](/media/a.webp "My caption")')
    expect(html).toContain('<figcaption>My caption</figcaption></figure>')
    expect(html).not.toContain('title=')
  })

  it('escapes captions', () => {
    expect(renderMarkdown('![a](/a.webp "<b>x</b>")').html).toContain('&lt;b&gt;x')
  })
})

describe('format', () => {
  it('keeps the original time when the day is unchanged', () => {
    const iso = '2026-12-18T06:00:00Z'
    expect(fromDateInput(toDateInput(iso), iso)).toBe(iso)
    expect(fromDateInput('', iso)).toBeNull()
  })

  it('uses the current time for today, so a post is not scheduled by accident', () => {
    const today = toDateInput(new Date().toISOString())
    expect(Math.abs(Date.parse(fromDateInput(today, null)!) - Date.now())).toBeLessThan(5000)
  })

  it('splits lists and pluralizes', () => {
    expect(splitList(' a, ,b ')).toEqual(['a', 'b'])
    expect([plural(1, 'entry', 'entries'), plural(2, 'entry', 'entries')]).toEqual(['1 entry', '2 entries'])
  })
})

it('profile survives a round trip through the form', () => {
  const profile: Profile = {
    name: 'A', role: '', affiliation: '', summary: '', portrait_url: null, phone: '', email: null,
    links: [], experience: [], education: [], projects_intro: '',
    projects: [{ title: 'P', role: '', tech: ['x', 'y'], repo_url: null, description: '', image_url: null, image_caption: '' }],
    skills: [{ name: 'S', items: ['1', '2'] }],
    soft_skills: ['Calm, focused', 'Clear'],
    updated_at: '2026-12-18T06:00:00Z',
  }
  const { updated_at: _, ...expected } = profile
  expect(fromForm(toForm(profile))).toEqual(expected)
})
