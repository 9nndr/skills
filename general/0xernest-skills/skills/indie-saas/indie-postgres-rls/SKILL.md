---
name: indie-postgres-rls
description: Supabase Postgres + Row Level Security + Drizzle ORM stack for indie SaaS — covers MongoDB vs Postgres decision, per-user data isolation via RLS policies, the critical distinction between Supabase-client queries (RLS-enforced via user JWT) vs Drizzle direct connection (RLS-bypassed by default via service role), JSONB for schemaless fields, and dev/prod schema workflows. Make sure to use this skill whenever the user mentions choosing a database, MongoDB vs Postgres / SQL vs NoSQL, schema design, per-user data, Row Level Security, Drizzle, or integrating Supabase Auth with their tables — even when they don't say "RLS" explicitly.
---

# Indie Postgres + RLS Stack

Supabase Postgres = DB + Auth + Storage + Realtime + Edge Functions, one bill, one dashboard. Drizzle ORM gives you typed queries and migration management.

The single most misunderstood thing about this stack: **RLS only protects queries that run under a user role with a JWT**. If you make a connection that uses the `postgres` superuser (which `DATABASE_URL` typically does), RLS is silently bypassed. The "Two paths to the database" section below is the part nobody can afford to skim.

## Why Postgres + RLS over MongoDB

The schemaless-vs-schemaful argument has shifted. In 2026:

- Postgres JSONB columns cover the "I want to add fields without migration" use case
- `drizzle-kit push` syncs schema changes in dev as fast as MongoDB save-and-go
- RLS does per-user filtering at the database layer — *when configured correctly*
- Supabase bundles Auth + Storage + Realtime in the same project; MongoDB Atlas is just the database

MongoDB still wins in two narrow cases: heavy geospatial queries (though PostGIS exists) or applications where every user's schema is genuinely different (think CMS engine where users define their own content types).

## Two paths to the database — and what RLS does in each

This is the part that most tutorials skip and where most data leaks happen.

| Path | Connection identity | Sees RLS? | Use for |
|---|---|---|---|
| **`@supabase/supabase-js` from a request handler** | `anon` role + user's JWT injected from cookie/header | **Yes — `auth.uid()` returns user.id** | User-scoped reads/writes ("my posts", "my settings") |
| **`@supabase/supabase-js` with service role key** | `service_role` role | **No — bypasses RLS** | Admin tasks: cron jobs, backfills, server-side maintenance |
| **Drizzle over `postgres-js`/`pg` with `DATABASE_URL`** | `postgres` superuser by default | **No — bypasses RLS** | Migrations, admin queries, type-safe complex joins on trusted data |
| **Drizzle with transaction-scoped role + JWT** | `authenticated` role + `request.jwt.claims` set per transaction | **Yes** | Advanced: when you need Drizzle's types AND user-scoped RLS |

**The default `DATABASE_URL` Supabase gives you is the superuser.** A naive `drizzle(postgres(process.env.DATABASE_URL!))` setup bypasses every RLS policy you wrote. This is a footgun.

## Setup

### Install

```bash
npm i @supabase/supabase-js @supabase/ssr
npm i drizzle-orm postgres
npm i -D drizzle-kit
```

### Drizzle for migrations + admin (NOT for user-scoped queries by default)

```ts
// db/admin.ts — explicitly named "admin" so the bypass is visible
import { drizzle } from 'drizzle-orm/postgres-js'
import postgres from 'postgres'

// This connects as postgres superuser. RLS is BYPASSED on this client.
// Use only for: migrations, cron jobs, server-side admin tasks.
const client = postgres(process.env.DATABASE_URL!)
export const dbAdmin = drizzle(client)
```

```ts
// drizzle.config.ts
import { defineConfig } from 'drizzle-kit'
export default defineConfig({
  schema: './db/schema.ts',
  out: './db/migrations',
  dialect: 'postgresql',
  dbCredentials: { url: process.env.DATABASE_URL! },
})
```

### Supabase client for user-scoped queries (the safe default)

```ts
// lib/auth.ts
import { createServerClient } from '@supabase/ssr'
import { cookies } from 'next/headers'

export async function getSupabase() {
  const cookieStore = await cookies()
  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,  // anon key + cookie's user JWT
    {
      cookies: {
        getAll: () => cookieStore.getAll(),
        setAll: (toSet) => toSet.forEach(({ name, value, options }) =>
          cookieStore.set(name, value, options)),
      },
    }
  )
}

export async function getUser() {
  const { data: { user } } = await (await getSupabase()).auth.getUser()
  return user
}
```

This client uses the **anon key**, not the service role key. When the user is logged in, their JWT travels in the cookie. PostgREST forwards the JWT to Postgres which sets `request.jwt.claims` and `auth.uid()` returns the user's id. RLS sees them as `authenticated`.

## Schema design example

```ts
// db/schema.ts
import { pgTable, uuid, text, timestamp, jsonb, index } from 'drizzle-orm/pg-core'

export const posts = pgTable('posts', {
  id: uuid().defaultRandom().primaryKey(),
  // FK to auth.users — do NOT duplicate user email/name here
  userId: uuid('user_id').notNull(),
  title: text().notNull(),
  content: text(),
  // anything volatile → JSONB column, no migration when shape changes
  metadata: jsonb().$type<{
    tags?: string[]
    cover?: string
    customFields?: Record<string, unknown>
  }>(),
  createdAt: timestamp('created_at').defaultNow(),
}, (t) => ({
  userIdx: index('posts_user_idx').on(t.userId),
}))
```

The pattern: stable fields get their own column (typed, indexed, queryable). Volatile fields go in a `metadata: jsonb()` column. You get strict typing on the stable shape and zero-migration flexibility on the rest.

## RLS — the policies that actually protect you

Two non-obvious requirements:

1. **`TO authenticated`** on every policy — otherwise the policy applies to the `anon` role too, which is reachable by anyone holding your `NEXT_PUBLIC_SUPABASE_ANON_KEY` (i.e. everyone).
2. **`WITH CHECK`** on `INSERT` and `UPDATE` — `USING` filters which rows the user sees; `WITH CHECK` validates the values they're trying to write. Without it, a user could UPDATE someone else's row to belong to them, then read it.

```sql
ALTER TABLE posts ENABLE ROW LEVEL SECURITY;

CREATE POLICY "users see own posts"
  ON posts FOR SELECT
  TO authenticated
  USING ((SELECT auth.uid()) = user_id);

CREATE POLICY "users insert own posts"
  ON posts FOR INSERT
  TO authenticated
  WITH CHECK ((SELECT auth.uid()) = user_id);

CREATE POLICY "users update own posts"
  ON posts FOR UPDATE
  TO authenticated
  USING ((SELECT auth.uid()) = user_id)
  WITH CHECK ((SELECT auth.uid()) = user_id);

CREATE POLICY "users delete own posts"
  ON posts FOR DELETE
  TO authenticated
  USING ((SELECT auth.uid()) = user_id);
```

The `(SELECT auth.uid())` wrap is a [Supabase performance recommendation](https://supabase.com/docs/guides/database/postgres/row-level-security#use-select-statements) — Postgres caches it per query instead of evaluating per row.

Now in your code:

```ts
// Server Component — uses the Supabase client from getSupabase() above
const supabase = await getSupabase()
const { data } = await supabase.from('posts').select('*')
// RLS automatically returns only rows where auth.uid() = user_id
```

**Security default**: a table with RLS enabled and no policies = deny all. A table with RLS *disabled* = anyone with the anon key reads everything. Always enable RLS on every table in the `public` schema, even tables you think are admin-only.

## Drizzle with RLS — when you really need it

If you need Drizzle's complex queries AND user-scoped RLS, you have to set the role and JWT context inside a transaction. This is more involved than supabase-js and is only worth it when supabase-js can't express the query.

```ts
// db/user.ts — user-scoped Drizzle client
import { drizzle } from 'drizzle-orm/postgres-js'
import { sql } from 'drizzle-orm'
import postgres from 'postgres'

const pool = postgres(process.env.DATABASE_URL!, { prepare: false })
const dbRaw = drizzle(pool)

export async function withUserContext<T>(
  jwt: string,
  fn: (db: typeof dbRaw) => Promise<T>
): Promise<T> {
  return await dbRaw.transaction(async (tx) => {
    await tx.execute(sql`SET LOCAL ROLE authenticated`)
    await tx.execute(sql`SET LOCAL request.jwt.claims = ${jwt}::jsonb`)
    return fn(tx)
  })
}
```

Call it from a route handler that has access to the JWT:

```ts
const session = (await (await getSupabase()).auth.getSession()).data.session
if (!session) return new Response('Unauthorized', { status: 401 })

const posts = await withUserContext(JSON.stringify({ sub: session.user.id, role: 'authenticated' }), (tx) =>
  tx.select().from(postsTable).innerJoin(/* complex multi-table query */)
)
```

This costs an extra round-trip per request (the SET LOCAL statements), so use supabase-js for hot paths and reserve this for queries supabase-js can't express well.

## Dev vs prod schema workflow

```bash
# DEV — change schema, push, keep coding. Like MongoDB save-and-go.
pnpm drizzle-kit push

# PROD — versioned SQL with a paper trail
pnpm drizzle-kit generate     # writes SQL to db/migrations/
pnpm drizzle-kit migrate      # applies to prod DB
```

Vercel build hook:

```json
{ "scripts": { "build": "drizzle-kit migrate && next build" } }
```

The reason for two modes: `push` rewrites schema in-place which can drop data on incompatible changes. Fine in dev. Catastrophic in prod. Versioned migrations give you rollback.

## Types come from the schema

```ts
import { posts } from '@/db/schema'

type Post = typeof posts.$inferSelect      // SELECT result shape
type NewPost = typeof posts.$inferInsert   // INSERT input shape
// Don't hand-write interface Post {} — drifts the moment you add a column.
```

## When to use which client (the corrected table)

| Case | Use | Why |
|---|---|---|
| User-scoped CRUD on a single table | `supabase.from('posts').select(...)` | RLS enforced, zero setup |
| Complex joins / aggregations / window functions on user-scoped data | `withUserContext()` + Drizzle | RLS enforced + Drizzle types |
| Cron jobs, backfills, admin endpoints | `dbAdmin` (Drizzle superuser) | Intentionally bypasses RLS |
| Migrations, schema introspection | `drizzle-kit` / `dbAdmin` | Bypasses RLS |
| Edge runtime | supabase-js (HTTP-based) | postgres-js is not Edge-compatible |

## Growing into more

| Signal | Add |
|---|---|
| Tables > 5 | Drizzle for migrations becomes essential |
| Team / org permissions | `SECURITY DEFINER` functions with explicit auth checks |
| Tables > 1M rows | Partial indexes, BRIN, partitioning |
| Search across text columns | `pg_trgm` extension |
| Semantic / similarity search | `pgvector` extension |
| Realtime UI sync | Supabase Realtime |

## What to skip — see `references/anti-patterns.md`

MongoDB for new SaaS, manual `WHERE user_id` filtering, Prisma, self-hosted Postgres, `db:push` in production, duplicating Supabase `auth.users` into `public.users`, **RLS without `TO authenticated`**, **Drizzle direct connection for user-scoped queries**.
