---
parent-skill: bitrix
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/bitrix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Audit — Bitrix Smells

## Calling cached code correct without checking the key

Seeing a managed-cache wrapper and assuming caching is fine misses the real bug — a key that
omits a varying input (language, user group, page) serves one user's data to everyone, and a
missing tag means the cache never invalidates on content change.

**Why:** The presence of cache code does not mean the key and invalidation are correct; those are where cache bugs hide.

**Fix:** Verify the cache key covers every input the result depends on and that tags are registered so
content edits invalidate it; raise a finding when either is wrong.

## Missing that a hit-based agent drifts

Reading an agent's interval as its real schedule misses that a hit-based agent only runs when a
page is requested, so on a low-traffic site a "every 5 minutes" agent can fire hours late.

**Why:** Agents without cron are scheduled by page hits, not wall-clock time, so the registered interval is a ceiling, not a guarantee.

**Fix:** Check whether the agent runs from cron (`BX_CRONTAB`); if a time-critical agent is hit-based,
raise a reliability finding recommending the move to OS cron.

## Flagging all legacy API as a defect

Treating every `CModule::IncludeModule` or `$APPLICATION` call as a high-severity finding
floods the report — stable, isolated legacy code that works is debt, not a defect, and on very
old cores the D7 equivalent may not even exist.

**Why:** Legacy API is often the only option on old Bitrix cores, and working legacy code carries low risk until it must change.

**Fix:** Score legacy/D7 mixing by inconsistency and churn, keep severity modest for stable isolated
legacy, and only raise it where the mix actively causes bugs or blocks a needed change.

## Hot iblock reads left uncached

Missing the highest-impact cache smell — a hot iblock or ORM read (homepage, catalog, menu)
executed on every request with no managed cache — because it is spread across templates rather
than in one obvious place.

**Why:** Uncached hot reads dominate page time and DB load on Bitrix sites, so they are usually the largest performance win the audit can surface.

**Fix:** Wrap the hot read in managed cache keyed over all varying inputs with tag invalidation, and
size the finding's impact by request volume (see bitrix/cache-layers).
