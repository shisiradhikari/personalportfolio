import DOMPurify from 'dompurify'
import MarkdownIt from 'markdown-it'

export interface Heading {
  id: string
  text: string
}

// Raw HTML in posts is shown as text, and the output is sanitized as a second layer.
const md = new MarkdownIt({ html: false, linkify: true, typographer: false })

// An image alone in a paragraph becomes a figure; its title is the caption.
md.core.ruler.push('figures', (state) => {
  const { tokens } = state
  for (let i = 1; i < tokens.length - 1; i++) {
    const children = tokens[i].children
    if (tokens[i].type !== 'inline' || children?.length !== 1 || children[0].type !== 'image') continue
    if (tokens[i - 1].type !== 'paragraph_open') continue
    tokens[i - 1].tag = 'figure'
    tokens[i + 1].tag = 'figure'
    const caption = children[0].attrGet('title')
    if (!caption) continue
    children[0].attrs = children[0].attrs!.filter(([name]) => name !== 'title')
    const open = new state.Token('figcaption_open', 'figcaption', 1)
    const text = new state.Token('text', '', 0)
    text.content = String(caption)
    children.push(open, text, new state.Token('figcaption_close', 'figcaption', -1))
  }
})

function headingId(text: string, used: Set<string>): string {
  const base =
    'section-' +
    text
      .toLowerCase()
      .replace(/[^\p{L}\p{M}\p{N}]+/gu, '-')
      .replace(/^-|-$/g, '')
  let id = base
  for (let n = 2; used.has(id); n++) id = `${base}-${n}`
  used.add(id)
  return id
}

export function renderMarkdown(source: string): { html: string; headings: Heading[] } {
  const env = {}
  const tokens = md.parse(source, env)
  const headings: Heading[] = []
  const used = new Set<string>()
  tokens.forEach((token, i) => {
    if (token.type !== 'heading_open') return
    // The page title is the only h1, so "#" in a post is treated as "##".
    if (token.tag === 'h1') token.tag = tokens[i + 2].tag = 'h2'
    const text = (tokens[i + 1].children ?? []).map((child) => child.content).join('')
    const id = headingId(text, used)
    token.attrSet('id', id)
    if (token.tag === 'h2') headings.push({ id, text })
  })
  return { html: DOMPurify.sanitize(md.renderer.render(tokens, md.options, env)), headings }
}
