# Anti-patterns: indie-postgres-rls

## MongoDB for a new indie SaaS

The historical "schemaless = faster iteration" argument is mostly gone. JSONB columns in Postgres cover ad-hoc fields. `drizzle-kit push` makes dev-mode schema changes as fast as MongoDB. Meanwhile you lose: RLS (per-user security at DB layer), good SQL joins, integrated Auth via Supabase, mature query planner. Atlas free tier is also more restrictive than Supabase's.

→ Supabase Postgres + JSONB for volatile fields. Migrate to MongoDB only if you have a real geospatial-heavy or per-user-schema use case.

## Manual `WHERE user_id = req.user.id` in every query

Every place you forget is a data leak. Code review catches some but not all. A new contributor (or future-you in a hurry) will miss one.

→ Enable RLS. Write the policy once. Database refuses to return other users' rows even if your query forgets to filter.

## Prisma

Prisma's separate DSL (a non-TypeScript schema language) is an extra surface to learn and maintain. The generated client is large, slows builds, and is finicky on Edge runtime. Query performance has well-known cliffs (N+1 from include patterns, no SQL escape hatch in many cases).

→ Drizzle. Pure TypeScript schema, lighter generated code, fewer surprises, escape hatch to raw SQL is easy.

## Self-hosted Postgres on Railway / Render / Fly

Backups, replication, connection pooling, point-in-time recovery, extension updates — these are full-time-job problems if you do them wrong. Supabase and Neon handle all of it.

→ Supabase (most batteries included) or Neon (serverless, branching).

## `db:push` in production

`drizzle-kit push` directly applies schema diff. On incompatible changes (rename, type change) it can drop columns and their data. There's no audit trail.

→ Dev: `push`. Prod: `generate` + `migrate`. The migration files become your DB history.

## Duplicating Supabase `auth.users` to a `public.users` table

When you copy email/name from `auth.users` to your own `users` row, those two copies drift the moment the user updates their email. Now your app shows old data, or worse, sends emails to the old address.

→ `auth.users` is the truth source for identity. `public.users` (if you need it) holds only business fields (plan, stripe_customer_id, preferences) and joins to `auth.users.id` via foreign key.

## Disabling RLS "because policies are annoying"

A table with RLS disabled is readable by anyone with your anon key — and the anon key is in your client bundle, visible to the world.

→ Every public-schema table has RLS enabled. Default deny. Write the four CRUD policies and move on.

## Subqueries in RLS policies that hit other tables on every row

```sql
-- ❌ runs the team membership query for every row in posts
CREATE POLICY ... USING (
  EXISTS (SELECT 1 FROM team_members WHERE user_id = auth.uid() AND team_id = posts.team_id)
)
```

For large tables this becomes seconds per query.

→ Keep simple policies on hot paths (`auth.uid() = user_id`). For complex permission checks, use `SECURITY DEFINER` functions, or denormalize the permission into the row itself.

## Chinese or emoji in column / table names

```sql
CREATE TABLE "用户" ("名字" text);   -- ❌
```

Backup tools, SQL clients, ORM tooling, and debugging tools all handle Unicode identifiers inconsistently. You will hit a tool that breaks on them.

→ Snake_case English for schema. Display strings live in your i18n files.

## Using Supabase Storage as a public CDN for high-traffic assets

Supabase Storage isn't CDN-architected. Egress costs are higher than a real CDN. For public assets at scale you'll pay more and get worse latency.

→ Private user files in Supabase Storage. Public static assets in Cloudflare R2 + Cloudflare Images, or Vercel's Image Optimization.
