---
parent-skill: project-analysis
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/project-analysis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Audit — Project Analysis

## Dedupe and merge findings before ranking

Between scanning and ranking, merge findings that describe the same root cause —
union their evidence and tags, keep the highest severity and impact — so one issue
is ranked once, not several times under different domains.

**Why:** Un-merged duplicates inflate the count and let one problem occupy several slots in
the Top 20, crowding out distinct issues.

## Delegate each phase to its specialist skill

Treat this skill as the hub — delegate recon to audit/stack-detection, scoring and
banding to audit/roi-prioritization, and formatting to audit/findings-report, while
keeping the end-to-end order and the finding schema consistent across them.

**Why:** The hub coordinates the pass; pushing the specialist logic down keeps each step
focused and lets the phases be reused and tested independently.
