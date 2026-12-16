---
name: project-audit-roi
description: >-
  Analyze a brownfield PHP codebase end to end: detect the stack, run domain scans (PHP,
  security, performance, refactoring, framework), deduplicate findings, and deliver the top
  issues ranked by ROI with evidence. Use when the user asks to audit a project, review
  technical debt, or prioritize fixes.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [audit/stack-detection, audit/roi-prioritization, audit/project-analysis, audit/php, audit/security, audit/performance, audit/refactoring, audit/laravel, audit/findings-report]
---

<!-- generated: source recipes/project-audit-roi/recipe.yaml — do not edit -->

# Real Project Audit → Top fixes by ROI

## When to use

- Full project audit with ranked, evidence-backed fixes
- Technical-debt review before a launch or handover
- Multi-framework brownfield triage

## When NOT to use

- Fixing a single known bug — use the relevant implementation skill
- Greenfield scaffolding — use a framework recipe

## Bundled skills (load in order)

1. **audit/stack-detection** — Detect PHP version, frameworks, and modules from the repo
2. **audit/roi-prioritization** — Score and rank findings by ROI
3. **audit/project-analysis** — Orchestrate recon → scan → dedupe → rank → deliver
4. **audit/php** — PHP version drift, deprecated APIs, autoload smells
5. **audit/security** — OWASP issues, secrets, auth/CSRF gaps
6. **audit/performance** — N+1, missing indexes, uncached hot paths
7. **audit/refactoring** — God classes, dead code, untested hot paths
8. **audit/laravel** — Framework-specific findings (selected by stack-detection)
9. **audit/findings-report** — Top 20 by ROI + quick wins + strategic backlog

## Integration wiring

- **audit/stack-detection + audit/project-analysis** — Stack detection selects which framework audit (e.g. audit/laravel, audit/bitrix) runs.
- **audit/roi-prioritization + audit/findings-report** — ROI ranks findings; the report renders Top 20 + quick wins + strategic backlog.

## Production checklist

- [ ] Every finding carries path:line evidence
- [ ] Findings deduplicated across domain scans
- [ ] Output sorted by ROI, not raw severity
- [ ] Top 20 separated from quick wins and strategic backlog
