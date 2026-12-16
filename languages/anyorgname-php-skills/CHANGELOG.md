# Changelog

All notable changes to php-skills. Format: phase-based milestones toward v0.1.0.

## [0.1.0] — Phase 4: Autonomous Factory & Full Ecosystem

- **Skill Factory** (`@php-skills/factory`, §30): release watchers, impact
  analyzer (blast radius + reverse source index), work-order manifests, agent
  orchestrator (planner/executor/reviewer), PR factory (sandbox PR bodies),
  metrics KPIs, roadmap gap detection.
- **Codegen** (`@php-skills/codegen`, §11): source registry + reliability
  weights, deterministic L3 version-note regeneration, compat-matrix updates.
- Mock-release e2e proven (`laravel@13.0.0-mock`, `php@8.5.0-mock`) — impact →
  work orders → codegen → compile/eval/score verify → PR bundle; idempotent.
- `factory.yml` release-driven CI; `factory learn` live; factory metrics
  (maintainer-hours/release well under the 8h target).
- 30 Solution Recipes; factory-driven greenfield growth across packs.

## [0.0.3] — Phase 3: Runtime & Observability

- Execution Engine (`@php-skills/executor`, §35): plan/schedule/run/validate,
  contract auto-composition, self-heal hooks, execution eval.
- Telemetry & Learning Loop (`@php-skills/telemetry`, §32): rollups, health,
  `factory learn`.
- Deprecation pipeline (§33) with the `laravel/mix → laravel/vite` example.
- Audit pack (§9.9) and 7 secondary-framework packs (§28).

## [0.0.2] — Phase 2: Framework Expansion

- Solution Recipes (§5.5), Skill Contracts (§5.6), Plugin API (§31),
  Compatibility Resolver (§34); Symfony / Bitrix / WordPress P0 packs.

## [0.0.1] — Phase 1: Knowledge Core (MVP)

- Atoms → Compiler → Skill Graph → Validator → Scorer → Eval → CLI.
- 10 Golden Skills at ≥ 95/100; ADR/RFC governance.
