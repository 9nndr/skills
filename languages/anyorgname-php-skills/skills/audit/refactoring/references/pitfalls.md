---
parent-skill: refactoring
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/refactoring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Audit — Refactoring Smells

## Dynamic calls flagged as dead code

Code invoked only via reflection, magic methods, `call_user_func`, container
autowiring, or framework routing looks unreferenced to a static analyzer and gets
wrongly flagged as dead.

**Why:** PHP resolves many calls at runtime, so static reachability under-reports what is actually used.

**Fix:** Before deleting, grep for the symbol as a string, check DI config, routes, event maps,
and Bitrix agents/handlers; lower confidence on the finding when dynamic use is plausible.

## Every finding rated the same severity

Assigning the same severity and effort to every finding flattens the ROI ranking into
the order you happened to find things, defeating the point of prioritisation.

**Why:** When all scores are equal, roi_score no longer discriminates and the backlog is effectively unordered.

**Fix:** Calibrate each axis independently against the evidence — blast radius for impact, defect
likelihood for severity, realistic hours for effort — so scores spread and the ranking sorts.

## Judging god classes by line count alone

Flagging every large file as a god class produces noise — a 600-line class with one
clear responsibility and stable history is not the same risk as a 300-line class that
touches five concerns and changes every sprint.

**Why:** Size is a weak proxy; responsibility count and change frequency are what make a class dangerous.

**Fix:** Score god-class findings on responsibilities, fan-in/fan-out, and churn, not raw lines,
and set effort/impact accordingly so stable large classes rank low.
