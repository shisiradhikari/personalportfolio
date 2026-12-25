const format = (options: Intl.DateTimeFormatOptions) => {
  const formatter = new Intl.DateTimeFormat('en-US', options)
  return (iso: string | null) => (iso ? formatter.format(new Date(iso)) : '')
}

export const longDate = format({ year: 'numeric', month: 'long', day: 'numeric' })
export const mediumDate = format({ year: 'numeric', month: 'short', day: 'numeric' })
export const longMonth = format({ year: 'numeric', month: 'long' })
export const shortMonth = format({ year: 'numeric', month: 'short' })

export const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`

export const countWords = (text: string) => text.split(/\s+/).filter(Boolean).length
export const readingMinutes = (text: string) => Math.max(1, Math.ceil(countWords(text) / 200))

export const splitList = (text: string) =>
  text
    .split(',')
    .map((part) => part.trim())
    .filter(Boolean)

/** ISO timestamp to the local yyyy-mm-dd used by <input type="date">. */
export function toDateInput(iso: string | null): string {
  if (!iso) return ''
  const date = new Date(iso)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

/** Local date to a timestamp. Keeps the original time if the day is unchanged; today means now. */
export function fromDateInput(value: string, original: string | null): string | null {
  if (!value) return null
  if (original && toDateInput(original) === value) return original
  const now = new Date()
  if (toDateInput(now.toISOString()) === value) return now.toISOString()
  return new Date(`${value}T00:00:00`).toISOString()
}
