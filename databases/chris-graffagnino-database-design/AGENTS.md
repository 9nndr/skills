# Database Design — Agent Guide

Relational database design and SQL best practices for building software applications.
Defaults target **PostgreSQL 16+** and **MySQL 8.0+ (InnoDB)**; engine differences are
called out explicitly in the references.

> This file is the cross-tool entry point (Codex, Cursor, and other `AGENTS.md`-aware
> harnesses). Claude reads `SKILL.md` instead — both point at the same `references/`.
> For an orientation overview of what this guidance covers, read this file and `SKILL.md`;
> Claude users can also run the `/database-design:help` slash command.

## When this guidance applies

Apply it whenever the task touches persistence: creating or altering tables, choosing
data types or keys, adding indexes, writing non-trivial queries, designing transactions,
planning a migration, or diagnosing a slow query or deadlock. If the task is "store this
data" or "make this query faster," this guidance applies.

## How to use it

Work the phases in order: **model → constrain → index → query → operate**. Each phase's
checklist lives in `SKILL.md`. To **audit existing** DDL, migrations, or queries rather
than design new ones, follow the **"Reviewing existing code"** section of `SKILL.md`,
which runs the same five phases as a review lens. (Claude users get this as a
`/database-design:review` slash command; everywhere else, just ask the agent to review
against this guidance.)

Unlike Claude's skill system, most harnesses do **not** auto-load the reference files — so
when a task matches one of the topics below, **open and read the matching file before
answering**:

| Read this file | When the task involves |
| --- | --- |
| `SKILL.md` | The phase checklists and core principles — read this first |
| `references/schema-design.md` | Schema modeling, normalization, keys, data types |
| `references/indexing-and-performance.md` | Indexing strategy, `EXPLAIN`, query tuning, N+1 |
| `references/transactions-and-concurrency.md` | Isolation levels, locking, deadlocks |
| `references/migrations-and-operations.md` | Online, forward-only migrations |
| `references/postgres.md` | PostgreSQL-specific behavior and gotchas |
| `references/mysql.md` | MySQL/InnoDB-specific behavior and gotchas |
| `references/antipatterns.md` | Common mistakes to avoid |
| `references/canonical-sources.md` | Authoritative external references |

## Core principles (summary — see `SKILL.md` for the full list)

1. **Correctness lives in the database, not the application.** Use constraints, foreign
   keys, and the right data types; app-layer validation is a UX nicety, not a guarantee.
2. **Model the data, then fit the queries.** Start normalized (aim for 3NF); denormalize
   only against a measured, named query, and write down why.
3. **Every table needs a key**, plus constraints that make illegal states unrepresentable.
4. **Indexes are a trade** — add them for real access paths, not speculatively.
5. **Measure before optimizing.** `EXPLAIN (ANALYZE, BUFFERS)` (Postgres) or
   `EXPLAIN ANALYZE` (MySQL 8.0.18+) is the source of truth.
6. **Migrations are forward-only and online** — assume production data and live traffic.

## Note for harnesses without file-on-demand loading

If your model has no tool to read files mid-task (e.g. a raw API call with no agent loop),
inline the relevant `references/*.md` into the system prompt, or run a retrieval step that
injects the file matching the query. The content is model-agnostic; only the delivery
mechanism differs.
