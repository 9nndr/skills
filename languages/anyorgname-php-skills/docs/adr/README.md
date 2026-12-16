# Architecture Decision Records

Accepted decisions distilled from the master specification. Each ADR is immutable
once Accepted; supersede it with a new ADR rather than editing history.

## Numbering

Four-digit, monotonically increasing. Never reuse a number; gaps are allowed
(reserved / withdrawn). New proposals start as an RFC in `docs/rfc/`.

## Index

- [ADR-0001](0001-atoms-first-knowledge-model.md) — Atoms-first knowledge model (§9.0, §9.3, §9.5)
- [ADR-0002](0002-skill-graph-as-canonical-relation-store.md) — Skill Graph as canonical relation store (§5.4)
- [ADR-0003](0003-decision-engine-two-level-model.md) — Decision Engine (two-level model) (§6.7)
- [ADR-0004](0004-knowledge-layers-l1-l2-l3.md) — Knowledge Layers L1/L2/L3 (§10)
- [ADR-0005](0005-skill-factory-platform.md) — Skill Factory Platform (§30)
- [ADR-0006](0006-solution-recipes-vs-in-skill-recipes.md) — Solution Recipes vs in-skill recipes (§5.5)
- [ADR-0007](0007-agent-behavior-strategy-layer.md) — Agent Behavior Strategy layer (§6.8, §9.10)
- [ADR-0008](0008-skill-quality-scoring-dimensions.md) — Skill Quality scoring dimensions (§14.1)
- [ADR-0009](0009-versioned-schema-registry.md) — Versioned schema registry (§9.2.5)
- [ADR-0010](0010-plugin-api-extensibility-without-fork.md) — Plugin API — extensibility without fork (§31)
- [ADR-0011](0011-telemetry-learning-loop.md) — Telemetry & Learning Loop (§32)
- [ADR-0012](0012-skill-deprecation-policy.md) — Skill Deprecation Policy (§33)
- [ADR-0013](0013-compatibility-resolver.md) — Compatibility Resolver (§34)
- [ADR-0014](0014-skill-contracts.md) — Skill Contracts — typed I/O (§5.6)
- [ADR-0015](0015-execution-engine.md) — Execution Engine (§35)

## Constitutional change gate

Changes to constitutional paths (see `governance.yaml`) require an Accepted ADR
referenced in the PR (validator rule **E026**). See §20.18.
