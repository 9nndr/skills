# Anti-patterns: indie-i18n-next-intl

## i18next on App Router for a new project

i18next was designed for Pages Router. The App Router adapter forces nearly every translation site into a Client Component, defeating Server Component rendering and ballooning the client bundle. New tutorials and ecosystem features (parallel routes, streaming, Server Actions) assume next-intl.

→ next-intl for new App Router projects.

## Three or more languages on day 1

Maintenance cost per language is ~30% (new strings translate, marketing copy reviewed in N languages, support load in N languages). Pre-revenue, this drains all your time for languages no one is paying you in.

→ Ship en + zh. Add other languages when paying users from those markets exist.

## Hardcoding strings then i18n-ing later

Going back to wrap every visible string in `t('...')` after the fact is hours of mechanical work and inevitably misses strings buried in `aria-label`, `placeholder`, error messages, alt text, page titles, meta descriptions.

→ Start with `t('Component.label')` from your first component. The dev cost is the same; the post-hoc cost is enormous.

## Inter font with Chinese text and no CJK fallback

Inter contains no Chinese glyphs. When the browser hits a Chinese character, it falls back to the OS default sans-serif — different on macOS (PingFang), Windows (Microsoft YaHei), Linux (varies). Mixed English/Chinese paragraphs end up with two font heights mid-line.

→ Font stack: `'Inter', 'PingFang SC', 'Microsoft YaHei', 'Noto Sans SC', sans-serif`. Or use Geist/Cal Sans with the same CJK chain.

## Putting AI-translated marketing on prod without review

"立即开始" → "Begin Immediately" is technically correct, idiomatically dead. Same for "解锁更多功能" → "Unlock More Functions". These hurt conversion.

→ AI-translate to draft, human-edit marketing headlines and CTAs. UI microcopy (button labels, placeholders, validation messages) is usually fine raw.

## `useTranslations` inside Server Actions

```ts
// ❌ Server Actions are not React components — hooks throw
'use server'
async function submit() {
  const t = useTranslations('Form')   // runtime error
}

// ✅
'use server'
async function submit() {
  const t = await getTranslations('Form')
}
```

→ `useTranslations` is React hook; only valid inside Server/Client Components. For async server code (Server Actions, Route Handlers, background jobs), use the async `getTranslations`.

## Including `/api` in the i18n matcher

```ts
// ❌ now your client must send /api/en/users or /api/zh/users
export const config = { matcher: '/(.*)' }
```

Webhooks, third-party callbacks, and your own fetch calls don't know about locale.

→ Exclude API: `matcher: ['/((?!api|_next|.*\\..*).*)']`. Server-side translation needs in API routes use `getTranslations({ locale: 'zh' })` explicitly.

## Full-width ￥ for CNY

`￥` (U+FFE5, full-width) has different glyph width across browsers and breaks number column alignment. `¥` (U+00A5) is the consistent choice.

→ Use `¥` or rely on `Intl.NumberFormat({ style: 'currency', currency: 'CNY' })` to pick the right one.

## `word-break: break-all` for CJK/English mixed text

This rule breaks English words mid-character (`unbeli|evable`). It "fixes" CJK overflow but creates a different problem.

→ `overflow-wrap: anywhere`. It breaks at safe boundaries (after CJK characters, between Latin words).

## Storing long marketing copy in JSON

JSON strings are awkward for paragraphs — no Markdown rendering, manual escapes for quotes, no syntax highlighting in your editor.

→ Long-form content (blog posts, marketing landing copy >200 chars) lives in `content/[locale]/*.mdx` and loads via next-intl's MDX support. Keep JSON for short labels and microcopy.
