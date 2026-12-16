# Caching Strategy Skill

> Make your app fast by caching at every layer, from browser to database.

## Install

```bash
npx skills add YepAPI/skills --skill caching-strategy
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to implement multi-layer caching across your entire stack. It covers browser Cache-Control headers, CDN edge caching, Redis application caching with the cache-aside pattern, and React Query/TanStack Query stale time configuration, including cache invalidation strategies that actually work.

## Key Features

- **Multi-Layer Caching** — sets up caching at browser, CDN, application (Redis), and query layers so every request hits the fastest available source
- **Stale-While-Revalidate** — serves cached content instantly while refreshing in the background, so users never wait for fresh data
- **Cache-Aside with Redis** — implements the check-cache-first, fetch-on-miss, write-to-cache pattern with proper TTLs and namespaced keys like `cache:users:123`
- **React Query Integration** — configures `staleTime` and `gcTime` for TanStack Query so client-side data stays fresh without over-fetching
- **Tag-Based Invalidation** — tags cached entries by entity type so mutations can invalidate all related cache entries at once, preventing stale data

## Use Cases

- Caching expensive API responses to cut server costs and speed up page loads
- Setting up Redis-based session storage that survives server restarts
- Caching database queries that run on every page view but rarely change
- Configuring CDN headers for static assets with immutable cache-busting hashes

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
