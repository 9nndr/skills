---
name: indie-i18n-next-intl
description: Bilingual (English + Chinese) i18n for indie Next.js App Router SaaS using next-intl. Covers the complete next-intl App Router setup (i18n/request.ts, next.config.ts plugin, NextIntlClientProvider, defineRouting, middleware), /en /zh subpath routing, useTranslations vs getTranslations, CJK font fallback stack, and an AI-assisted zh→en translation workflow. Make sure to use this skill whenever the user mentions adding language support, internationalization, en+zh / 中英双语, locales, supporting overseas + China users, or asks "i18next vs next-intl" — even when they don't explicitly say "i18n".
---

# Indie i18n with next-intl

en + zh subpath routing, Server-Component-rendered translations, CJK fonts that don't fall back to ugly sans-serif.

## Why next-intl over i18next

i18next was designed for the Pages Router era. In App Router, every i18next translation hook forces a Client Component, defeating Server Component rendering and shipping translations to the client unnecessarily. next-intl was built for App Router and renders translations on the server by default.

| | next-intl | i18next |
|---|---|---|
| App Router | first-class | needs client adapter |
| Server Components | translates on server | usually client-only |
| Subpath routing (`/en`, `/zh`) | built-in middleware | hand-rolled |
| Learning curve | ~1 hour | half a day |

## The complete setup (all five pieces)

next-intl needs five files wired together. Missing any one of them produces cryptic "config not found" / "messages undefined" errors at runtime. Set up all of them up-front.

```
app/
├── [locale]/             # all user-facing routes wrap in [locale]
│   ├── layout.tsx        # root html/body, loads messages, NextIntlClientProvider
│   ├── page.tsx
│   └── pricing/page.tsx
├── api/                  # API routes stay OUT of [locale]
└── layout.tsx            # OPTIONAL — only if you have non-localized routes too

messages/
├── en.json
└── zh.json

i18n/
├── routing.ts            # defineRouting — single source for locales
└── request.ts            # per-request message loader

middleware.ts             # locale detection + redirect
next.config.ts            # createNextIntlPlugin wraps your config
```

### 1. Install

```bash
npm i next-intl
```

### 2. `i18n/routing.ts` — locales in one place

```ts
import { defineRouting } from 'next-intl/routing'

export const routing = defineRouting({
  locales: ['en', 'zh'],
  defaultLocale: 'en',
  localePrefix: 'always',  // /en/* and /zh/*, never /
})
```

`localePrefix: 'always'` makes both URLs explicit. Set `'as-needed'` if you want the default locale at `/` (rarer for SaaS — explicit prefixes are friendlier to SEO and link sharing).

### 3. `i18n/request.ts` — per-request config

```ts
import { getRequestConfig } from 'next-intl/server'
import { hasLocale } from 'next-intl'
import { routing } from './routing'

export default getRequestConfig(async ({ requestLocale }) => {
  const requested = await requestLocale
  const locale = hasLocale(routing.locales, requested) ? requested : routing.defaultLocale

  return {
    locale,
    messages: (await import(`../messages/${locale}.json`)).default,
  }
})
```

This is the function next-intl calls on every server render to figure out which locale and which message bundle to serve. Without this file, server components throw "no configuration found".

### 4. `next.config.ts` — wrap with the plugin

```ts
import createNextIntlPlugin from 'next-intl/plugin'

const withNextIntl = createNextIntlPlugin('./i18n/request.ts')

export default withNextIntl({
  // your normal Next.js config here
})
```

The plugin path argument points at the file you just created. Without this wrapper, the request config never gets loaded.

### 5. `middleware.ts` — locale detection on every request

```ts
import createMiddleware from 'next-intl/middleware'
import { routing } from './i18n/routing'

export default createMiddleware(routing)

export const config = {
  matcher: ['/((?!api|_next|.*\\..*).*)'],
}
```

The matcher excludes `/api/*` (programmatic callers, no Accept-Language) and static assets. Reusing `routing` here means you have one source of locale truth across middleware, request config, and components.

### 6. `app/[locale]/layout.tsx` — provider + locale validation

```tsx
import { NextIntlClientProvider, hasLocale } from 'next-intl'
import { notFound } from 'next/navigation'
import { routing } from '@/i18n/routing'

export default async function LocaleLayout({
  children,
  params,
}: {
  children: React.ReactNode
  params: Promise<{ locale: string }>
}) {
  const { locale } = await params
  if (!hasLocale(routing.locales, locale)) notFound()

  return (
    <html lang={locale}>
      <body>
        <NextIntlClientProvider>{children}</NextIntlClientProvider>
      </body>
    </html>
  )
}
```

`NextIntlClientProvider` is required for any Client Component that calls `useTranslations`. Server Components don't need a Provider — they read messages directly from the request config — but Client Components do.

## Translation files

```
messages/
├── en.json
└── zh.json
```

```json
// messages/en.json
{ "Hero": { "title": "Ship faster, alone", "cta": "Get started" } }

// messages/zh.json
{ "Hero": { "title": "一个人也能快速发布", "cta": "立即开始" } }
```

## Using translations in components

```tsx
// Server Component — works because i18n/request.ts loaded messages
import { useTranslations } from 'next-intl'

export default function Page() {
  const t = useTranslations('Hero')
  return (
    <>
      <h1>{t('title')}</h1>
      <button>{t('cta')}</button>
    </>
  )
}
```

```tsx
// Client Component — same hook, works because NextIntlClientProvider wraps the tree
'use client'
import { useTranslations } from 'next-intl'

export function CTAButton() {
  const t = useTranslations('Hero')
  return <button>{t('cta')}</button>
}
```

```ts
// Server Action / async server function (NOT a component) — async API
import { getTranslations } from 'next-intl/server'

export async function sendWelcomeEmail(userId: string) {
  const t = await getTranslations('Email.Welcome')
  await sendEmail({ subject: t('subject'), body: t('body') })
}
```

Rule of thumb: `useTranslations` works wherever hooks work (Server + Client Components, with the Provider in scope). `getTranslations` is async and works in any server-side function including Server Actions, Route Handlers, and background jobs.

## AI-assisted translation flow

Writing all your copy twice is painful. Workflow that works for indie:

1. **Write everything in your stronger language first**. Fill `messages/zh.json` (or `en.json`) end-to-end.
2. **One-shot LLM translate** to the other:
   ```
   Translate this JSON to natural <target language> marketing copy.
   Keep all keys and ICU format strings ({name}, {count, plural, ...}) unchanged.
   ```
3. **Human-edit marketing copy only**. UI microcopy (button labels, placeholders) is fine raw-AI. Marketing headlines and CTAs deserve a human pass — they drive conversion.
4. **For new keys**: write in primary language, AI fills the other, you diff-review.

## CJK fonts: stop the ugly default

Most common Chinese-rendering bug: developers set `font-family: Inter` and Chinese falls back to the OS default sans-serif. Windows → Microsoft YaHei. macOS → PingFang SC. Linux → varies. Mixed paragraphs end up with two different font heights mid-line.

```css
/* app/globals.css */
body {
  font-family:
    'Geist',                    /* English */
    -apple-system,
    'PingFang SC',              /* macOS Chinese */
    'Microsoft YaHei',          /* Windows Chinese */
    'Noto Sans SC',             /* web-loaded fallback */
    sans-serif;
}

html[lang="zh"] body { font-size: 15px; }  /* CJK reads bigger at the same px */
body { overflow-wrap: anywhere; }           /* not word-break: break-all */
```

`overflow-wrap: anywhere` handles long URLs and CJK/English mixed text. `word-break: break-all` is a common mistake — it breaks English words mid-character (`unbeli|evable`).

## Numbers, dates, currency

next-intl wraps `Intl.*`:

```tsx
import { useFormatter } from 'next-intl'

function Price() {
  const f = useFormatter()
  return <span>{f.number(99, { style: 'currency', currency: 'CNY' })}</span>
  // zh-CN: ¥99.00   en-US: CN¥99.00
}
```

Use real `¥` (U+00A5), not the full-width `￥`. Full-width breaks alignment in number columns.

## Routing strategy

| Strategy | URL shape | Pick when |
|---|---|---|
| **Subpath** (default) | `app.com/en` `app.com/zh` | Single brand, simplest SEO |
| Subdomain | `en.app.com` `zh.app.com` | Different backends per region |
| Separate domain | `app.com` + `app.cn` | Mainland China ICP filing required |

Start with subpath. Migrate to separate domain only when you actually need ICP filing.

## What to skip — see `references/anti-patterns.md`

i18next on App Router, three+ languages day 1, hardcoded strings, Inter without CJK fallback, `useTranslations` inside Server Actions, **skipping `i18n/request.ts` or `next.config.ts` plugin** (will not work without them).
