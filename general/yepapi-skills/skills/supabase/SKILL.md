---
name: supabase
description: "Supabase with RLS enforcement, proper auth, edge functions, and type generation."
homepage: https://yepapi.com/skills/supabase
metadata:
  tags: [supabase, database, auth, postgres]
---

# Supabase

## Rules

- **RLS is mandatory** — never create a table without Row Level Security policies
- Use `supabase.auth.getUser()` server-side (verifies JWT), not `getSession()` (reads cookie only)
- Generate TypeScript types from schema: `npx supabase gen types typescript`
- Edge Functions for server-side logic — Deno runtime, `serve()` handler
- Realtime subscriptions: channel pattern with `on('postgres_changes', ...)`
- Storage: bucket policies for access control, `createSignedUrl()` for private files
- Use Supabase client helpers: `@supabase/ssr` for Next.js, not raw `@supabase/supabase-js`
- Migrations in `supabase/migrations/` — never modify production schema manually

## Avoid

- Tables without RLS enabled — this is a security vulnerability
- `getSession()` for auth checks — it doesn't verify the JWT
- Direct database URLs in client code — always use the Supabase client
- `service_role` key in client-side code — this bypasses RLS
