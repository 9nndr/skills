# Rate Limiting Skill

> Stop abusive traffic before it takes your app down.

## Install

```bash
npx skills add YepAPI/skills --skill rate-limiting
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to implement production-grade rate limiting using token bucket and sliding window algorithms. It covers Redis-backed counters (including Upstash for serverless), per-user and per-IP identification, proper HTTP headers, and tiered limits for different subscription plans.

## Key Features

- **Token Bucket & Sliding Window** — uses the right algorithm for each endpoint: token bucket for general API routes, sliding window for auth and login
- **Redis/Upstash Counters** — stores rate limit state in Redis so it works across multiple instances and serverless invocations, with native Upstash support via `@upstash/ratelimit`
- **Proper 429 Responses** — returns `429 Too Many Requests` with `Retry-After` and `X-RateLimit-Remaining` headers so clients can back off gracefully
- **Tiered Rate Limits** — configures separate limits by subscription tier (free, pro, enterprise) pulled from JWT claims or database lookups
- **Middleware-First Architecture** — applies rate limiting as middleware with sensible defaults (100 req/min general, 5 req/min auth) and per-route overrides

## Use Cases

- Protecting your API from abuse without blocking legitimate users
- Preventing brute force attacks on login and password reset endpoints
- Enforcing per-user quotas based on subscription tier in a SaaS app
- Rate limiting webhooks and public form submissions to prevent spam floods

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
