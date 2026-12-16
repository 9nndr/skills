# SQL Injection Skill

> Your AI just concatenated user input into a SQL query — an attacker types `' OR 1=1 --` and downloads your entire database

## Install

```bash
npx skills add YepAPI/skills --skill sql-injection
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to always use parameterized queries and ORM query builders instead of string-concatenating user input into SQL. SQL injection has been the number one web vulnerability for over two decades. Without this skill, your AI writes queries like `WHERE id = ${userId}` with template literals — one crafted input and an attacker can read, modify, or delete every row in your database.

## Key Features

- **Parameterized Queries by Default** — Every database query uses parameter placeholders ($1, ?, :param), so user input is treated as data, never as SQL commands
- **ORM-First Patterns** — Uses Prisma and Drizzle query builders that are injection-safe by default, and knows how to use their raw query methods safely when needed
- **Dynamic Query Guards** — Validates column and table names against strict allowlists for ORDER BY and dynamic queries where parameterization cannot protect identifiers
- **Least-Privilege Connections** — Database connections use limited-privilege users so even a successful injection cannot DROP tables or access other databases

## Use Cases

- AI builds a search endpoint with `WHERE name LIKE '%${query}%'` — an attacker ends the string and appends `UNION SELECT password FROM users` to extract credentials
- AI adds a sort feature with `ORDER BY ${req.query.sort}` — since ORDER BY cannot be parameterized, an attacker injects a subquery that extracts data one character at a time
- AI uses Prisma's `$queryRawUnsafe()` with string concatenation instead of the safe tagged template `$queryRaw` — the "Unsafe" in the name is there for a reason
- AI connects to the database as root — a successful injection gives the attacker admin access to every database on the server

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
