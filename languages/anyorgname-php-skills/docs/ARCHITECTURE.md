# Architecture (Phase 1 — Knowledge Core)

php-skills is an **atoms-first knowledge platform**. Skills are compiled outputs,
not the source of truth.

## Data flow

```text
knowledge/atoms/{pack}/{skill}/            ← CANONICAL (authored)
  _skill.yaml   (manifest: tier, maturity, version scope, tags)
  *.yaml        (one Knowledge Atom per file)
        │
graph/fragments/{pack}/{skill}.yaml        ← CANONICAL edges (authored)
        │
        ▼  @php-skills/graph   merge → graph/relations.yaml → export JSON
        ▼  @php-skills/compiler  (reads atoms + graph)
skills/{pack}/{skill}/SKILL.md             ← GENERATED (do not edit)
skills/{pack}/{skill}/references/*.md      ← GENERATED
        │
        ▼  @php-skills/scorer   → quality/scores/{pack}/{skill}.json
        ▼  @php-skills/eval     ← eval/scenarios/{pack}/{skill}.yaml
        ▼  @php-skills/validator (E001–E045 subset)
```

## Packages

| Package | Role |
|---------|------|
| `@php-skills/core` | Shared: YAML, schema (ajv), version registry, atom/skill/graph loaders, markdown helpers |
| `@php-skills/graph` | Merge fragments, validate (E017–E020, DAG), export, path/deps/alternatives/orphans |
| `@php-skills/compiler` | Atoms + graph → SKILL.md + references; Decision Engine renderer; frontmatter sync |
| `@php-skills/scorer` | 10-dimension Skill Quality (§14.1) |
| `@php-skills/eval` | Deterministic activation + decision/graph eval (§15.2) |
| `@php-skills/validator` | E001–E045 subset + markdown linter + ADR gate (E026) |
| `@php-skills/cli` | `php-skills` command surface incl. `golden status` |

## Key invariants

- **Determinism.** Same atoms + graph → byte-identical SKILL.md (E013 drift gate).
  The generated header is timestamp-free for reproducible builds.
- **Graph-derived frontmatter.** `requires`/`related`/`supersedes`/`behavior` are
  synced from graph edges; never hand-edited (E019).
- **Schema versions.** Every data surface carries an integer version validated
  against `knowledge/schemas/versions.yaml` (E027).
- **Closed graph.** Every edge endpoint must be an existing skill (E017);
  `depends-on`/`extends` form a DAG (E018).

## Deferred to later phases (NOT implemented in Phase 1)

Skill Factory (§30), Plugin API (§31), Telemetry (§32), Deprecation automation
(§33), Compatibility Resolver (§34), Execution Engine (§35), Solution Recipes
pack (§5.5), Skill Contracts planner (§5.6). Their ADRs (0005, 0006, 0010) are
Accepted as design decisions; the code is intentionally absent.
