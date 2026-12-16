# Anti-patterns: indie-nextjs-saas

Each item: **what to avoid**, **why**, **what to do instead**.

## Pages Router for a new project (2026)

The whole ecosystem (next-intl, shadcn, server actions, streaming, PPR) assumes App Router. Tutorials for Pages Router are stale. Authentication libraries have inferior Pages adapters now. You will fight the framework on every feature.

→ App Router by default. Pages Router only when migrating a legacy app.

## tRPC in a single-product Next.js repo

tRPC solves "share types between separate frontend and backend packages in a monorepo." A single Next.js repo already shares types — Server Actions are type-safe end-to-end, zod gives you input validation, and there's no network boundary to bridge. Adding tRPC means: more boilerplate, more concepts (procedures, routers, middleware), and a dependency that gets in the way when you want to use Server Components.

→ Server Action + zod for mutations. Server Component for reads. Route Handler only for external callers.

## pnpm workspace / Turborepo for one product

A monorepo's value is sharing code across packages with versioning and build caching. You don't have packages. You have one app. The cost is real: more complex build config, more places for `node_modules` to break, harder for new contributors (or future-you) to onboard.

→ Single repo, single `package.json`. Promote to monorepo only when you have a second deployable that needs to share code.

## Edge runtime everywhere

Edge runtime is fast at the network edge but lacks Node APIs. `pg`, `sharp`, anything using `node:crypto` or `node:fs` breaks. Debugging is harder (no `console.log` in Edge dev tools). The latency win is real but invisible to your first 1000 users.

→ Node runtime default. Switch specific routes to Edge only when you've identified a global-latency-sensitive endpoint AND the libs it needs are Edge-compatible.

## Building your own CI

Jenkins, CircleCI, GitLab CI all require setup, secret management, and ongoing maintenance. Vercel runs builds on every push, and GitHub Actions handles lint/test/format checks. Together they cover the common case for $0.

→ Vercel for builds and deploys. GitHub Actions for pre-merge checks (lint, type-check, test).

## `NEXT_PUBLIC_*` for secrets

Any env var prefixed with `NEXT_PUBLIC_` is inlined into the client bundle and visible to anyone with DevTools. Putting `STRIPE_SECRET_KEY` there is "publish my secret to the world."

→ Server-only secrets have no prefix. Use `@t3-oss/env-nextjs` to mark them `server` so accidental client-side usage fails at build time.

## Server Component fetches its own Route Handler

```tsx
// ❌
async function Page() {
  const res = await fetch('http://localhost:3000/api/posts')
  const posts = await res.json()
}

// ✅
async function Page() {
  const posts = await db.select().from(postsTable)
}
```

The bad version does an extra network roundtrip, loses type safety, and breaks during build (no server to fetch). The good version calls the DB function directly.

→ Direct service/DB call in Server Components. Route Handlers exist for external callers.

## `export const dynamic = 'force-dynamic'` globally

This opts the entire app out of static generation and ISR. You lose SEO benefits, edge caching, and pay for every request. Most pages don't actually need to be dynamic.

→ Default static. Mark specific routes dynamic when their content genuinely changes per-request and you can't use `revalidate`.

## Redux / Jotai / Recoil day 1

Server Components hold their own state on the server. URL state via `nuqs` covers shareable filter state. `useState` covers UI state. You may never need a global store. Adding one day 1 is a guess at a problem you don't yet have.

→ Reach for global store only when you have a measured pain (e.g., 3+ components want the same client state and prop drilling is genuinely painful).

## Marketing pages and app pages share one layout

Marketing wants distinctive typography, hero CSS, full-bleed sections, no auth check. App wants sidebar, auth gate, body padding, dashboard fonts. Combining them in one root layout means every marketing tweak risks breaking the app, and vice versa.

→ Route groups: `(marketing)/layout.tsx` and `(app)/layout.tsx`. The root layout stays minimal (just `<html><body>` + providers).
