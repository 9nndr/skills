# Database Design

A model-agnostic, practical operating manual for designing relational schemas and writing correct, performant SQL when building software applications.

The guidance is plain Markdown with no model-, vendor-, or tool-specific instructions — it works with any AI coding agent (Claude, Codex, Cursor, open-source models) or as a reference for humans. Only the *activation layer* differs by tool; the content never changes. See [Using it with your agent](#using-it-with-your-agent).

Defaults target **PostgreSQL 16+** and **MySQL 8.0+ (InnoDB)**, with engine-specific differences called out explicitly.

## What it covers

- **Schema modeling & normalization** — representing the domain truthfully, aiming for 3NF, and denormalizing only against measured queries
- **Data types, keys & constraints** — making illegal states unrepresentable in the database, not just the app
- **Indexing & query performance** — choosing indexes for real access paths, reading `EXPLAIN (ANALYZE, BUFFERS)`, and avoiding N+1s
- **Transactions, isolation & locking** — correctness under concurrency and diagnosing deadlocks
- **Migrations & operations** — forward-only, online migrations that assume production data and live traffic
- **Postgres / MySQL gotchas & antipatterns** — what differs between engines and what to avoid

## How it's organized

| File | Purpose |
| --- | --- |
| `SKILL.md` | The index and phase checklists — **model → constrain → index → query → operate** (Claude entry point) |
| `AGENTS.md` | The same entry point for Codex and other `AGENTS.md`-aware harnesses |
| `references/schema-design.md` | Schema modeling and normalization |
| `references/indexing-and-performance.md` | Indexing strategy and query tuning |
| `references/transactions-and-concurrency.md` | Isolation, locking, and deadlocks |
| `references/migrations-and-operations.md` | Online, forward-only migrations |
| `references/postgres.md` | PostgreSQL-specific guidance |
| `references/mysql.md` | MySQL-specific guidance |
| `references/antipatterns.md` | Common mistakes to avoid |
| `references/canonical-sources.md` | Source material and further reading |
| `.claude/commands/database-design/help.md` | Optional `/database-design:help` slash command (Claude only) |
| `.claude/commands/database-design/review.md` | Optional `/database-design:review` slash command (Claude only) |

Start with `SKILL.md`, then open the matching file in `references/` for depth on any topic.

## Using it with your agent

The reference material is identical everywhere — only how the content reaches the model differs by tool:

- **[Claude](https://claude.com/claude-code)** — packaged as a skill via `SKILL.md`. It activates automatically for tasks involving schema design, SQL, indexing, migrations, or query performance, triggering on phrases like "design a schema", "create table", "add an index", "slow query", "EXPLAIN", "migration", "deadlock", "Postgres", and "MySQL". Two slash commands ship in `.claude/commands/database-design/`: `/database-design:help` for an overview of what the skill covers, and `/database-design:review` to audit a file, directory, or the current diff against the skill.
- **Codex and other `AGENTS.md`-aware harnesses** — read `AGENTS.md`, which mirrors `SKILL.md` and points at the same references. Most of these tools do not lazy-load files, so open the matching `references/*.md` when a task calls for depth.
- **Cursor / Windsurf** — copy the content into a rules file (e.g. `.cursor/rules/*.mdc`).
- **Raw model APIs with no agent loop** — inline `SKILL.md` (and the relevant references) into the system prompt, or inject them via a retrieval step. The YAML frontmatter is inert in this context and can be stripped.
- **Humans** — read the files directly; they stand on their own as a database-design reference.

## License

[MIT](LICENSE)
