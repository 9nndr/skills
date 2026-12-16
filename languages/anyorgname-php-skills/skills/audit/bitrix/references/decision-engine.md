---
parent-skill: bitrix
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/bitrix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Audit — Bitrix Smells

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Does the smell sit in working legacy code you must not rewrite, degrade runtime
reliability or performance (agents, cache), or leak a module boundary / concentrate logic
in a god-object?

├── Leaky module boundary or god-object: → Maintainability — business logic packed into component.php or templates, or a module
reaching into another module's internals instead of its public API. Emit a finding;
remediation is extract logic into classes/services and call across modules only via their API.

├── Working legacy code path: → Report the legacy/D7 mixing as a finding, but the remediation must be legacy-safe — propose
a scoped, reversible D7 migration as a separate task, never an opportunistic rewrite during
an unrelated change. Keep effort honest; big migrations rank lower.

└── Degrades runtime reliability or performance: → High impact — agent pile-up, hit-based agents drifting under low traffic, or cache misuse
(no cache on hot data, wrong keys, missing tag invalidation). Emit a finding; remediation is
move time-critical agents to cron and fix the managed-cache keys and tags.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Agent pile-up and cache misuse | Time-critical agents run on page hits and drift, or hot data is queried every request with<br>no managed cache, so the site is slow or jobs fire late in production. | Agents already run from cron and hot data is cached with correct keys and tag invalidation,<br>so there is no runtime degradation to rank. |
| 2 | Component god-objects and leaky module boundaries | Business logic is buried in component.php or templates, or modules reach into each other's<br>internals, so changes ripple unpredictably and nothing is testable. | Components are thin and modules already talk only through their public APIs, so the<br>boundaries are clean. |
| 3 | Legacy/D7 mixing in working code | The same feature mixes `C*`/$APPLICATION globals with D7 classes, making it inconsistent and<br>hard to maintain, but the code currently works. | New code already uses the D7 API consistently, or the legacy path is stable, isolated, and<br>rarely touched so a migration buys little. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| The agents table holds many overlapping or dead agents, or a time-critical agent runs on<br>page hits (not cron) so it drifts and fires late under low traffic. | Emit an AUD-BITRIX finding citing the agent registration as evidence; remediation is remove<br>dead agents and move time-critical ones to OS cron with `define('BX_CRONTAB', true)`. | The agents table lists only live agents and time-critical work runs on wall-clock cron rather<br>than depending on incoming traffic. |
| Hot iblock or ORM data is fetched every request with no managed cache, or cache keys omit<br>the varying inputs, or tagged cache is written without `registerTag` / never invalidated. | Emit an AUD-BITRIX finding citing the query or cache call as evidence; remediation is wrap<br>the read in managed cache with a key covering all inputs and register tags for invalidation. | The data is served from cache on repeat requests, the key varies with its inputs, and a<br>content change invalidates the tagged entry. |
| A component's `component.php` or `template.php` holds hundreds of lines of business logic,<br>direct DB access, and mixed concerns instead of delegating to classes. | Emit an AUD-BITRIX finding citing the component file:line as evidence; remediation is extract<br>the logic into classes/services the component thinly calls, keeping the template presentational. | component.php orchestrates only, the extracted classes are unit-testable, and the template<br>contains presentation, not business rules. |
| A single feature or file mixes legacy `CModule::IncludeModule`, `$APPLICATION`, `CIBlock*`<br>with D7 `\Bitrix\Main\Loader`, `Application`, and ORM, so the API surface is inconsistent. | Emit an AUD-BITRIX finding citing both the legacy and D7 lines as evidence; remediation is a<br>scoped, legacy-safe D7 migration proposed as a separate task, not an in-place rewrite. | The proposed migration is isolated and reversible, and any accepted change keeps the diff<br>confined without altering unrelated legacy behavior. |
| Code reaches into another module's internal classes, tables, or `include.php` internals<br>instead of calling its documented public API, or uses a module without `Loader::includeModule`. | Emit an AUD-BITRIX finding citing the cross-module reference as evidence; remediation is call<br>across modules only through their public API and guard usage with an inclusion check. | Cross-module calls go through the public API, module inclusion is checked before use, and the<br>internal coupling is removed. |
