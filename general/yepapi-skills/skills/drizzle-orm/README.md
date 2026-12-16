# Drizzle ORM Skill

> Type-safe database queries with zero abstraction cost — schema definition, migrations, relational queries, and prepared statements

## Install

```bash
npx skills add YepAPI/skills --skill drizzle-orm
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to use Drizzle ORM with proper schema definitions, the right migration workflow for dev vs production, type-safe queries with full TypeScript inference, relational queries with `db.query`, transactions, and prepared statements for performance. It prevents the common pitfalls: using `push` in production, forgetting `relations()` definitions so relational queries silently fail, N+1 query patterns, and missing indexes on foreign keys.

## Key Features

- **Type-safe schema and queries** — Defines tables with `pgTable()`/`mysqlTable()` and queries with `select().from().where()` giving full TypeScript autocomplete and type checking from schema to result
- **Push vs migrate workflow** — Uses `drizzle-kit push` for fast local iteration and `drizzle-kit generate` + `migrate` for production deployments with tracked migration history
- **Relational queries** — Sets up `relations()` helpers with `one()` and `many()` so `db.query.users.findFirst({ with: { posts: true } })` loads related data in a single query
- **Prepared statements** — Creates reusable prepared statements with `sql.placeholder()` for hot-path queries that skip the query builder overhead on every call
- **Transaction safety** — Wraps multi-step mutations in `db.transaction()` using the transaction client `tx` instead of the top-level `db` to ensure atomicity

## Use Cases

- You ask your AI to set up a database and it creates a Drizzle schema with properly typed columns, relations, indexes on foreign keys, and a configured Drizzle Kit config
- You prompt for a user query and it writes `db.select().from(users).where(eq(users.email, email))` with full type inference instead of raw SQL strings
- You ask for a dashboard that shows users with their posts and it uses `db.query.users.findMany({ with: { posts: true } })` instead of separate queries causing N+1
- You request a migration for a new column and it runs `drizzle-kit generate` to create a versioned migration file instead of `push` which leaves no history

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
