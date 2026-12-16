# ADR-0011: Telemetry & Learning Loop

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §32

## Context

Eval proves a skill is correct at merge time; it says nothing about whether a
skill is *used*, *accurate in production*, or *healthy over weeks*. Without a
time-series signal the platform cannot deprioritize stale or failing skills.

## Decision

Ship `@php-skills/telemetry`: opt-in event ingest (`telemetry/config.yaml`,
default off in consumer installs), deterministic rollups
(`telemetry/rollups/skills.json`), a health score with labels
(`healthy | declining | unused | dead | failing`, plus `unmeasured` when no data
exists yet), and a learning loop (`factory learn` → `telemetry/health/actions.json`).
Privacy: no user identity, project paths, or prompt text. Health scoring and the
learn loop are constitutional; seed/rollup content is data.

## Consequences

CLI: `telemetry rollup|health|report`, `factory learn`. `factory learn` only
auto-proposes work-orders/deprioritization; deprecate/merge/delete stay human.
Auto-execution of L3 work orders is Phase 4.
