# Supabase Skill

> Secure-by-default Supabase — RLS on every table, proper auth, edge functions, and generated types

## Install

```bash
npx skills add YepAPI/skills --skill supabase
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to use Supabase with security as the default, not an afterthought. It enforces Row Level Security on every table, uses `getUser()` instead of the unsafe `getSession()` for auth verification, generates TypeScript types from your schema, and uses `@supabase/ssr` for server-side rendering. Without this skill, AI agents routinely skip RLS policies, use the service role key on the client, and write queries that expose every row in the database to every user.

## Key Features

- **RLS mandatory on all tables** — every new table gets Row Level Security enabled with explicit policies, because a table without RLS in Supabase is publicly readable by anyone with the anon key
- **`getUser()` over `getSession()`** — uses the server-verified `getUser()` for auth checks instead of `getSession()` which reads from the JWT and can be spoofed on the client
- **Type generation from schema** — runs `supabase gen types typescript` to generate types from your database schema so queries are fully typed instead of using `any` for every row
- **`@supabase/ssr` for server contexts** — creates Supabase clients correctly for server components, route handlers, and middleware using `@supabase/ssr` instead of the browser-only `createClient`
- **Edge functions done right** — writes Deno-based edge functions with proper CORS headers, error handling, and environment variable usage instead of mixing Node.js patterns into the Supabase runtime

## Use Cases

- You ask your AI to set up a users table and it creates the table with RLS enabled and a policy restricting rows to `auth.uid() = user_id` instead of leaving the table wide open
- You prompt for user profile fetching and it uses `getUser()` on the server to verify identity instead of trusting the JWT from `getSession()` that could be tampered with
- You ask for a real-time subscription and it sets up Supabase Realtime with proper channel management and RLS-respecting filters instead of a subscription that leaks data across users
- You request file uploads and it configures Supabase Storage with bucket policies and signed URLs instead of making a public bucket that anyone can read and write to

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
