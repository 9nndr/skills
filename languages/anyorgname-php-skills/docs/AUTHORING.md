# Authoring Guide — Knowledge Atoms

> Skills are **compiled**, never hand-written. You author **Knowledge Atoms**
> (`knowledge/atoms/{pack}/{skill}/*.yaml`), a per-skill manifest (`_skill.yaml`),
> a graph fragment (`graph/fragments/{pack}/{skill}.yaml`), and eval scenarios
> (`eval/scenarios/{pack}/{skill}.yaml`). The compiler produces `SKILL.md` +
> `references/`. Reference implementation: `knowledge/atoms/php/enums/`.

## Files per skill

```text
knowledge/atoms/{pack}/{skill}/_skill.yaml          # manifest (tier, maturity, version scope, tags)
knowledge/atoms/{pack}/{skill}/{skill}.{slug}.yaml  # one atom per file
graph/fragments/{pack}/{skill}.yaml                 # outgoing edges
eval/scenarios/{pack}/{skill}.yaml                  # >= 3 activation scenarios
```

## `_skill.yaml` manifest

```yaml
name: enums            # MUST equal the directory name
pack: php              # MUST equal the parent directory
tier: "1"              # "1" | "2" | "3"  (quote it)
maturity: stable       # draft | experimental | stable | lts | deprecated | archived
version: "1.0.0"       # content semver
title: PHP Enums       # H1 of the compiled SKILL.md
summary: >-            # 1–2 sentence WHAT — drives the compiled description
  Model fixed sets of named values with PHP 8.1+ enumerations.
author: php-skills/maintainers
review-by: "2027-06-01"
php: ">=8.1"
php-max: "8.4"         # optional
framework: laravel     # framework packs only
framework-min: "10.0"  # framework packs only
tags: [enums, php81, type-safety]
strategy: true         # ai-rules/strategy-* only
```

## Atom schema (atomVersion 3)

Required on every atom: `atomVersion: 3`, `id`, `title`, `type`, `layer`,
`skill`, `confidence`, `tags`. Non-example atoms also require `rule`.

- `id`: `{skill-name}.{slug}` in kebab-with-dots, e.g. `php-enums.rule-tryfrom-untrusted`.
- `type`: `trigger | anti-trigger | decision-rule | recipe-step | pitfall |
  anti-pattern | checklist-item | decision-tree-node | priority-matrix-row |
  decision-table-row | version-note | security-note | example | behavior-strategy`.
- `layer`: `1` immutable · `2` semi-static · `3` volatile.
- `compile-target`: routes the atom (see below).
- `remediation`: the "do instead" / "fix" for `anti-pattern` and `pitfall`.

### ⚠️ YAML rule — avoid `: ` inside plain scalars

A colon-then-space inside an unquoted value (e.g. `enum Status: string`,
`label(): string`) breaks YAML. **Use a block scalar** for any `rule`/`why`/
`remediation`/`good`/`wrong`/`why` that contains code or colons:

```yaml
rule: |
  Declare `enum OrderStatus: string` and list each case.
```

## Compiler routing (`compile-target`)

| Atom type | Goes to |
|-----------|---------|
| `trigger` | SKILL.md → When to use |
| `anti-trigger` | SKILL.md → When NOT to use |
| `decision-rule` (`skill-md`) | SKILL.md → Core guidance |
| `decision-rule` (`references/core.md`) | references/core.md + Best practices |
| `recipe-step` (group by `recipe-id`, order by `step-order`) | SKILL.md workflow + references/recipes.md |
| `anti-pattern` | SKILL.md table + references/anti-patterns.md |
| `pitfall` | SKILL.md Debugging/Common mistakes + references/pitfalls.md |
| `checklist-item` | SKILL.md → Production checklist (T2+) |
| `decision-tree-node` / `priority-matrix-row` / `decision-table-row` | references/decision-engine.md |
| `version-note` | references/version-differences.md |
| `security-note` | SKILL.md → Security (+ references/security.md if targeted) |
| `example` (canonical) | references/examples.md |
| `behavior-strategy` | SKILL.md → When / Never / Prefer / Avoid / Escalate |

## Decision Engine atoms (Tier 2+)

Group with a shared `engine-id`.

- `decision-tree-node`: `engine-id`, `tree-id`, `parent-id` (null for root),
  `branch-label`, `is-leaf`, and `question` (non-leaf) or `outcome` (leaf).
- `priority-matrix-row`: `engine-id`, `rank`, `option`, `choose-when`, `avoid-when`.
- `decision-table-row`: `engine-id`, `condition`, `action`, `verify`.

## Canonical Example (`type: example`, `canonical: true` — exactly one)

Requires `context`, `good`, `wrong`, `why`, and version-tagged fences
(```` ```php version=8.2 ````). Edge cases: T1 ≥ 0, T2 ≥ 1, T3 ≥ 3.

## Graph fragment

```yaml
skill: php/enums
graphVersion: 1
schemaVersion: "1.0"
edges:
  - to: php/typed-properties
    type: depends-on          # depends-on|related|alternative|supersedes|extends|
                              # composes-with|conflicts-with|see-also|constrains
    strength: required        # required|recommended|optional (optional field)
    reason: One clear sentence explaining the edge.
    bidirectional: true       # for related/alternative/composes-with
```

**Closed-graph rule:** every `to:` MUST reference a skill that exists in this
repo. `depends-on` and `extends` must stay acyclic (DAG).

## Eval scenarios (≥ 3)

```yaml
skill: php/enums
evalVersion: 1
scenarios:
  - prompt: "Implement a backed enum for order status in PHP 8.2"
    must-activate: true
    graph-chain: [php/typed-properties]     # prerequisite awareness
  - prompt: "Replace magic string constants with a type-safe enum"
    must-activate: true
    decision-outcome: backed                # T2+: exercises the Decision Engine
  - prompt: "Style this React component with Tailwind"
    must-activate: false                    # negative scenario
```

Include ≥ 1 negative scenario. T2+ needs ≥ 2 decision scenarios
(`decision-outcome` / `decision-table-row`). Ensure the skill's tags/triggers
contain the positive-prompt keywords so activation resolves.

## Quality contract (reach ≥ 95 / 100 for Golden Skills)

| Dimension | To score full |
|-----------|---------------|
| Coverage 12 | ≥3 triggers, ≥2 anti-triggers, (T2+) ≥5 checklist-items, ≥1 graph edge |
| Depth 12 | ≥5 decision-rules, ≥3 pitfalls, (T2+) Debugging section + ≥2 substantial reference files |
| Examples 10 | 1 canonical example, GOOD+BAD+WHY, version-tagged, edge cases per tier |
| Recipes 10 | ≥2 recipes for T2 (≥1 for T1, ≥5 for T3), ordered + verifiable |
| Decision Trees 12 | (T2+) tree ≥4 nodes, matrix ≥3 rows, table ≥5 rows; T1 auto-full |
| Anti-patterns 10 | ≥3 anti-patterns **and** ≥3 pitfalls, each with remediation |
| Versioning 10 | `php` set + ≥1 version-note |
| Testing 8 | ≥3 eval scenarios, activation precision ≥80%, (T2+) ≥2 decision scenarios |
| Performance 8 | perf note when tags include cache/queue/db/orm/query/redis/memory; else auto-full |
| Security 8 | ≥1 security-note when I/O/auth/input tags present; else auto-full |

## Self-verify

```bash
node packages/cli/bin/php-skills.mjs compile --skill={pack}/{name}
node packages/cli/bin/php-skills.mjs score   --skill={pack}/{name}
node packages/cli/bin/php-skills.mjs eval    --skill={pack}/{name}
node packages/cli/bin/php-skills.mjs validate --skill={pack}/{name}
```

## Skill Contracts (Phase 2, §5.6)

Stable Tier 2+ skills SHOULD declare a contract fragment describing typed I/O
so the planner can compose them. Write `contracts/fragments/{pack}/{skill}.yaml`:

```yaml
contractVersion: 1
schemaVersion: "1.0"
skill: security/jwt-php
confidence: 0.9
inputs:
  - id: http.api-routes-defined
    type: artifact
    required: true
    description: API routes with an api middleware group
    satisfied-by: [laravel/routing]
outputs:
  - id: auth.jwt-configured
    type: config
    description: JWT auth middleware + guard configured
preconditions:
  - id: stack.php-min
    check: profile.php >= "8.1"
    severity: error
cost:
  risk: medium
  tokens-estimate: 6000
```

Slot `type` ∈ `artifact | decision | config | infra | report | context`. The
compiler injects a `metadata.contract` summary + `## Skill contract` footer.
Validate with `php-skills contracts validate`.

## Solution Recipes (Phase 2, §5.5)

A recipe bundles skills: `recipes/{id}/recipe.yaml` (canonical) → `RECIPE.md`
(generated). Every skill in `skills.required` MUST exist and be `stable`/`lts`;
`load-order` MUST be a topological sort of the graph `depends-on` edges. Compile
with `php-skills recipes compile` (also writes recipe graph nodes).
