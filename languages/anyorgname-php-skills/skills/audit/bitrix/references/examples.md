---
parent-skill: bitrix
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/bitrix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Evidence-backed Bitrix findings ranked by ROI

_A brownfield 1C-Bitrix site has a hit-based agent that must run on time, an uncached
iblock query on the homepage, and a component.php mixing legacy and D7. The audit must
emit ROI-ranked findings (RU or EN), not prose._

## GOOD

```php version=8.2
// FINDINGS (sorted by roi_score desc). roi_score = (impact*severity*confidence)/effort
//
// - id: AUD-BITRIX-001
//   title: Time-critical agent runs on page hits, not cron (drifts under low traffic)
//   evidence: local/php_interface/init.php:64   // AddEventHandler-registered agent, no BX_CRONTAB
//   domain: bitrix
//   severity: 4  impact: 4  effort: 1  confidence: 0.9
//   roi_score: (4*4*0.9)/1 = 14.4
//   remediation: Move to OS cron with define('BX_CRONTAB', true) (see bitrix/kernel-main-module).
//   tags: [agents, cron, reliability]
//
// - id: AUD-BITRIX-002
//   title: Uncached iblock query on the homepage (runs every request)
//   evidence: local/templates/main/index.php:22   // CIBlockElement::GetList, no managed cache
//   domain: bitrix
//   severity: 3  impact: 4  effort: 2  confidence: 0.9
//   roi_score: (4*3*0.9)/2 = 5.4
//   remediation: Wrap in managed cache with a key over all inputs + tags (see bitrix/cache-layers).
//   tags: [cache, performance]
//
// - id: AUD-BITRIX-003
//   title: Legacy/D7 mixing in catalog component.php
//   evidence: local/components/acme/catalog/component.php:1-410  // CModule + \Bitrix\Main\Loader mixed
//   domain: bitrix
//   severity: 2  impact: 3  effort: 4  confidence: 0.8
//   roi_score: (3*2*0.8)/4 = 1.2
//   remediation: Propose a scoped, legacy-safe D7 migration as a separate task; do NOT rewrite in place.
//   tags: [legacy, d7]
```

## Edge Cases

### Agent already runs from cron

_When: The agent is registered but BX_CRONTAB is true so it runs on wall-clock time_

```php version=8.2
// Not emitted as a reliability finding: define('BX_CRONTAB', true) is set and
// cron/events.php invokes the agent runner. The interval is honored.
// evidence checked: bitrix/php_interface/cron_events.php:3
```

## BAD

```php version=8.2
// "Проект на Битриксе устарел: агентов слишком много, кеш почти не используется,
//  и везде мешается legacy с D7. Рекомендуем полностью переписать проект на D7."
//
// Нет id, нет path:line, нет severity/impact/effort, нет roi_score, нет сортировки,
// и предлагается полный переписывание вместо приоритизированных находок.
```

## WHY

The good output is discrete findings, each with a stable id, path:line evidence, calibrated
1-5 axes, a computed roi_score, and remediation linking to the fix skill — sorted so the
cheap agent-to-cron win (roi 14.4) leads and the expensive legacy migration (roi 1.2) sinks,
with legacy-safe remediation. The wrong output is unverifiable prose with no evidence, no
ranking, and a full-rewrite recommendation that ignores ROI and legacy risk. The edge case
shows not raising a reliability finding when the agent already runs from cron.
