# ADR-0013: Compatibility Resolver

- **Status:** Accepted
- **Date:** 2026-07-02
- **Spec source:** §34

## Context

Compatibility matrices (§13) are lookup tables; they do not push allowed/blocked
language features and substitutes into the agent's working context. Agents on a
PHP 7.4 project would otherwise use `enum`/`readonly` from newer skills.

## Decision

Ship a Compatibility Resolver (`@php-skills/resolver`) that takes an environment
profile (`resolver/schemas/profile.schema.json`) and emits a Constraints Manifest
(`resolver/schemas/manifest.schema.json`): stack validation (R001), effective PHP,
feature gates (`resolver/rules/php-language.yaml`), substitutes
(`resolver/rules/substitutes.yaml`, ≥10), infra rules, and a skill/atom filter.
Rule and schema files are constitutional; content is L2 (updated on releases).

## Consequences

Agents receive hard `blocked` constraints and `substitutes` before writing code.
CLI: `php-skills resolve`, `resolve check`, `profile validate`. Validator adds
R001–R003. Compiler profile injection and telemetry hooks are later phases.
