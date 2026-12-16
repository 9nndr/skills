---
name: indie-nextjs-saas
description: Indie / solo developer SaaS architecture on Next.js 15+ App Router, deployed to Vercel. Covers project structure (route groups, marketing vs app), data fetching choice (Server Components vs Server Actions vs Route Handlers), env validation, and what NOT to add early (no tRPC, no monorepo, no Edge runtime by default). Make sure to use this skill whenever the user mentions starting a new SaaS, building a side-project app, scaffolding Next.js, choosing project structure, picking between Server Components and Route Handlers, or asks "how should I organize my Next.js app" — even when they don't say the word "indie".
---

# Indie SaaS on Next.js

The architecture a single person can build, ship, and operate alone. Optimized for shipping a paying product fast, not for team scalability that doesn't exist yet.

## Why these choices

Indie devs lose to over-engineering, not under-engineering. tRPC, monorepos, Edge runtime, and custom infrastructure all solve problems that only appear after product-market fit. Pre-PMF, every extra moving piece is a tax on the one resource you actually have: the few hours you can put in tonight after your day job.

So this skill biases hard toward **defaults that survive 0 → 1000 paying users with zero re-architecture**, and explicitly names the things to NOT add until specific signals appear.

## Core defaults

```
Framework   Next.js 15+ App Router  (not Pages Router)
React       19, Server Components by default
Runtime     Node.js                 (not Edge — too many libs incompatible)
Hosting     Vercel                  (Hobby → Pro at scale)
Package     pnpm or npm
Repo        Single repo, NO monorepo, NO workspace
Build       `next build` default    (no custom Vite/Turbo wiring)
```

## File structure

```
app/
├── (marketing)/         # Public: landing, pricing, blog
│   ├── page.tsx
│   ├── pricing/
│   └── blog/
├── (app)/               # Authenticated: dashboard, settings
│   ├── layout.tsx       # session check → redirect to /login if absent
│   ├── dashboard/
│   └── settings/
├── (auth)/              # login / signup
├── api/                 # Route Handlers
│   ├── webhook/stripe/  # external callbacks live here
│   └── checkout/
├── layout.tsx           # root <html><body>
└── page.tsx             # home

components/
├── marketing/           # Hero, Pricing, FAQ, Footer
├── app/                 # Dashboard, Sidebar, DataTable
└── ui/                  # primitives (shadcn copies land here)

lib/
├── auth.ts              # Supabase session helpers
├── db.ts                # Drizzle / Supabase client
├── stripe.ts
├── email.ts             # Resend
└── env.ts               # @t3-oss/env-nextjs schema

db/schema.ts             # Drizzle schema
config.ts                # single-source brand + plan config (ShipFast convention)
middleware.ts            # session refresh + i18n redirect
```

The reason for splitting `(marketing)` and `(app)` route groups is that they need different layouts (marketing wants custom fonts/hero CSS; app wants sidebar/auth gate). Mixing them in one layout means changes to marketing styling can break the app, and vice versa.

## Where data fetching belongs

The three choices in App Router confuse most newcomers. Use this rule:

| Need | Use | Why |
|---|---|---|
| Read user's data to render a page | **Server Component** | Direct DB call, no API roundtrip, SEO-friendly |
| Form submission, mutation | **Server Action** | Co-located with form, type-safe, progressive enhancement |
| External webhook / third-party callback | **Route Handler** | Only choice for non-React callers |
| Internal data your own UI needs | **NOT Route Handler** | Use Server Component / Action — Route Handler adds a network hop for no benefit |

**Example: a dashboard page that lists posts and lets the user create one**

```tsx
// app/(app)/dashboard/page.tsx
import { db } from '@/lib/db'
import { posts } from '@/db/schema'
import { getUser } from '@/lib/auth'
import { eq } from 'drizzle-orm'

// Server Component — direct DB read, no fetch()
export default async function DashboardPage() {
  const user = await getUser()
  const items = await db.select().from(posts).where(eq(posts.userId, user.id))
  return <PostList items={items} createAction={createPost} />
}

// Server Action — form submission
async function createPost(formData: FormData) {
  'use server'
  const user = await getUser()
  await db.insert(posts).values({
    userId: user.id,
    title: formData.get('title') as string,
  })
  revalidatePath('/dashboard')
}
```

```ts
// app/api/webhook/stripe/route.ts — external caller, so Route Handler is correct
export async function POST(req: Request) {
  // Stripe webhook signature verification + DB sync
}
```

## Environment variables — validate at boot

Unvalidated env vars are the #1 source of "works on my machine" deploy failures. Catch missing/malformed values when the app starts, not when the first user hits the bug.

```ts
// lib/env.ts
import { createEnv } from '@t3-oss/env-nextjs'
import { z } from 'zod'

export const env = createEnv({
  server: {
    DATABASE_URL: z.string().url(),
    SUPABASE_SERVICE_ROLE_KEY: z.string().min(1),
    STRIPE_SECRET_KEY: z.string().startsWith('sk_'),
    STRIPE_WEBHOOK_SECRET: z.string().startsWith('whsec_'),
    RESEND_API_KEY: z.string().startsWith('re_'),
  },
  client: {
    NEXT_PUBLIC_SUPABASE_URL: z.string().url(),
    NEXT_PUBLIC_SUPABASE_ANON_KEY: z.string().min(1),
    NEXT_PUBLIC_POSTHOG_KEY: z.string().startsWith('phc_'),
    NEXT_PUBLIC_APP_URL: z.string().url(),
  },
  runtimeEnv: process.env,
})
```

Import `env` instead of `process.env.X` everywhere. Errors surface in `next build`.

## Deploy

Vercel + GitHub. Connect repo → set env vars in Vercel dashboard → every PR gets a preview deploy → merging to `main` ships to prod. No CI/CD config needed for the common case.

`vercel.json` only when you need to disable Vercel's own auto-deploy (when you prefer GitHub Actions to be authoritative): `{"github":{"silent":true}}`.

## When to add the things you skipped

| Signal | Add |
|---|---|
| > 5 DB tables, joins getting hard | **Drizzle ORM** (see `indie-postgres-rls`) |
| Same form validation logic in 3+ places | Extract zod schemas to `lib/schemas.ts` |
| Cross-page state | nuqs (URL state) first; then zustand if truly needed |
| Background jobs taking > 1s | **Trigger.dev v3** |
| Realtime UI updates | **Supabase Realtime** |

## Stay away from (until specific signal)

Detail in `references/anti-patterns.md`. The headline list:

- **tRPC** — Server Actions + zod cover this in single-repo Next.js
- **monorepo / Turborepo** — Solves cross-package sharing you don't have
- **Edge runtime as default** — Many libs incompatible; perf gain invisible at indie scale
- **Pages Router** — All new ecosystem assumes App Router
- **Custom CI** — Vercel + GitHub Actions covers the common case
- **Redux / Jotai / Recoil day 1** — Server Components reduce most need

## Companion skills

- `indie-postgres-rls` — DB + Auth layer
- `indie-payments-stripe` — Subscriptions
- `indie-ui-mixed` — Distinctive-looking UI without the AI vibe
- `indie-i18n-next-intl` — en + zh
- `indie-ops-stack` — Email + analytics + monitoring
