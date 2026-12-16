---
description: Show what the database-design skill covers and how to use it
argument-hint: "[optional topic — e.g. indexing, migrations, postgres]"
---

Print a concise help overview for the **database-design** skill. Do not start a design or
review task — this is a help/orientation command. Read `SKILL.md` if needed so the lists
below stay accurate, but keep the output short and skimmable.

**If a topic is given** (`$ARGUMENTS`), skip the general overview: name the one or two
`references/*.md` files that cover it, give a 2–3 line summary of what they contain, and
stop. If the topic doesn't match anything, say so and show the topic list instead.

**With no topic**, print this overview:

## Database Design — help

A model-agnostic operating manual for relational schema design and SQL.
Targets PostgreSQL 16+ and MySQL 8.0+ (InnoDB).

**Workflow — five phases:** model → constrain → index → query → operate.
Work the checklist for your phase in `SKILL.md`; open the matching reference for depth.

**Two modes:**
- *Designing* — describe the task ("design a schema", "add an index", "speed up this
  query") and the guidance applies automatically.
- *Reviewing existing code* — audit DDL, a migration, or a query against the phases. Run
  `/database-design:review [target]`, or follow the "Reviewing existing code" section of
  `SKILL.md`.

**Commands:**
- `/database-design:help [topic]` — this overview, or details on one topic.
- `/database-design:review [file | dir | diff]` — audit existing code against the skill.

**Reference topics** (open `references/<file>` for depth):
- `schema-design` — modeling, normalization, keys, data types, constraints
- `indexing-and-performance` — indexes, `EXPLAIN`, query rewriting, N+1
- `transactions-and-concurrency` — isolation, locking, MVCC, deadlocks
- `migrations-and-operations` — online schema change, backfills, partitioning
- `postgres` / `mysql` — engine-specific gotchas
- `antipatterns` — common mistakes and their fixes
- `canonical-sources` — authoritative books and docs

**Tip:** state your engine and version up front — much of the advice is engine-specific.
