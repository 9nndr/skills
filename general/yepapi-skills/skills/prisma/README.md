# Prisma Skill

> Schema design, migrations, and query optimization — no N+1 queries, no missing indexes, no skipped migrations

## Install

```bash
npx skills add YepAPI/skills --skill prisma
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to use Prisma correctly from schema design through query execution. It prevents the performance killers and workflow mistakes that AI-generated database code is notorious for: N+1 queries from lazy `include` usage, missing indexes on filtered and sorted columns, raw SQL when the Prisma Client API handles it fine, and schema changes applied directly to the database without migration files.

## Key Features

- **`select` over `include`** — fetches only the fields you need instead of pulling entire related models, keeping queries fast and payloads small
- **Proper migration workflow** — uses `prisma migrate dev` for local changes and `prisma migrate deploy` for production instead of `db push` in environments where you need migration history
- **Index-aware schema design** — adds `@@index` on columns used in `where`, `orderBy`, and `unique` constraints instead of relying on full table scans that collapse under real traffic
- **Transactions for multi-step operations** — wraps related writes in `prisma.$transaction()` so partial failures don't leave your database in an inconsistent state
- **Connection pooling and singleton** — uses a singleton `PrismaClient` instance in development (avoiding the "too many connections" error) and configures connection pooling for serverless environments

## Use Cases

- You ask your AI to build a blog with posts and comments and it uses `select` to fetch only the fields needed for each view instead of `include: { comments: true }` on every query pulling all comment data
- You prompt for a user search endpoint and the generated schema includes `@@index([email])` and `@@index([name])` instead of letting every search do a sequential scan across the entire users table
- You ask for an order creation flow and it wraps the order, line items, and inventory update in a `$transaction` instead of three separate queries that can partially fail
- You request a new `status` field on a model and it generates a migration file with `prisma migrate dev` instead of using `db push` which leaves no migration history for your team

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
