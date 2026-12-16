---
parent-skill: stack-detection
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/stack-detection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Audit — Stack Detection

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
What signal is available first — a committed composer.lock, only a loose
composer.json, or a framework directory with no composer at all?

├── composer.json only, no lock: → runtime-confirmed profile — treat the composer.json range as a hint, then confirm
the real version from the CI workflow and Dockerfile before emitting the profile.

├── composer.lock committed: → lock-based profile — read resolved versions from composer.lock, cross-check the
CI matrix, and emit a high-confidence stack-profile artifact.

└── No composer, framework tree only: → fingerprint profile — detect Bitrix from bitrix/modules and version.php, or legacy
PHP from directory layout, and emit a lower-confidence stack-profile flagged as such.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | composer.lock | A committed composer.lock exists — it pins the exact resolved versions actually<br>installed, giving the highest-confidence stack facts. | The lock is missing, stale relative to composer.json, or the project uses no<br>Composer at all. |
| 2 | CI and Dockerfiles | You need the true runtime PHP version and extension set, or the lock is absent —<br>CI matrices and Dockerfiles show what actually executes. | CI is absent or clearly out of date, in which case fall back to the lock or a<br>directory fingerprint. |
| 3 | Directory fingerprint | There is no Composer and no CI — infer the framework from the directory layout<br>(bitrix/modules, version.php, legacy structure) and flag the profile low-confidence. | Any Composer or CI evidence exists; a fingerprint is a guess and should never<br>override a resolved lock or a CI matrix. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A Bitrix directory exists but the version and edition are not obvious from Composer. | Read `bitrix/modules/main/classes/general/version.php` and list `bitrix/modules/`<br>to record the edition, core version, and installed modules with evidence pointers. | The profile names the Bitrix edition, core version, and module list, each with a<br>`path:line` pointer. |
| The CI workflow tests one PHP version while the Dockerfile or deploy target runs a<br>different one. | Record both versions in the profile, treat the production runtime as the audit<br>target, and raise a finding for the CI-versus-production version gap. | The profile lists both versions and a finding names the gap with evidence for each. |
| The primary framework is obvious but marker packages or directories hint at a<br>second stack (a Bitrix folder inside a Laravel app, a legacy include tree). | Add every detected framework to the profile with its own evidence pointer so the<br>domain scans cover the minority stack, not just the primary one. | The stack-profile lists all frameworks found, each with a distinct `path:line`<br>evidence pointer. |
| composer.json declares a wide PHP range but composer.lock pins a specific newer or<br>older version. | Record the resolved lock version as the audit target and raise a finding that the<br>declared constraint is misleading, citing both `path:line` locations. | The stack-profile php field equals the lock version and a drift finding references<br>both files. |
| The repository commits composer.json but not composer.lock, so resolved versions<br>are unknown. | Derive the runtime version from the CI matrix and Dockerfile, mark the profile<br>confidence as medium, and note the missing lock as its own finding. | The profile records a runtime-confirmed version and a finding flags the absent lock. |
