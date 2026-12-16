# Database Skill

> Design schemas that scale and write queries that stay fast.

## Install

```bash
npx skills add YepAPI/skills --skill database
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to design production-ready database schemas normalized to 3NF, implement proper indexing strategies, write version-controlled migrations with up and down scripts, use UUIDs for public-facing IDs, configure connection pooling for serverless, and optimize queries with `EXPLAIN ANALYZE`. It also covers soft deletes, realistic seed data, and automated backup strategies.

## Key Features

- **Schema Normalization** — normalizes to third normal form by default and only denormalizes when you have measured performance data justifying it, preventing the data anomalies that cause subtle bugs
- **Indexing Strategy** — indexes primary keys (automatic), foreign keys, and frequently filtered/sorted columns so queries stay fast as your tables grow from hundreds to millions of rows
- **Version-Controlled Migrations** — creates migrations with descriptive names and both up and down scripts so schema changes are reversible, reviewable in PRs, and consistent across environments
- **Serverless Connection Pooling** — configures PgBouncer, Prisma Accelerate, or Supabase pooler to prevent connection exhaustion in serverless environments where every request opens a new connection
- **Query Optimization** — uses `EXPLAIN ANALYZE` to identify slow queries, avoids `SELECT *` in favor of specific columns, and applies UUIDs for public-facing IDs with auto-increment integers for internal relations

## Use Cases

- Designing the database schema for a new SaaS product with users, teams, and subscription tiers
- Adding a new table with proper foreign keys, indexes, and a reversible migration script
- Optimizing a slow dashboard query that scans full tables instead of using indexes
- Setting up connection pooling for a Next.js app deployed on Vercel with a Supabase database

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
