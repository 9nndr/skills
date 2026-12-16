---
parent-skill: roi-prioritization
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/roi-prioritization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Audit — ROI Prioritization

## Ranking speculative findings as if they were certain

Scoring a shaky, might-be-a-false-positive finding at confidence 1.0 lets a guess
outrank a well-evidenced issue.

**Why:** Confidence is the term that keeps unproven findings from dominating the plan.

**Fix:** Set confidence to reflect the evidence strength (0.5 for a hunch, 0.9+ for a proven
pattern) and drop anything you cannot justify at 0.5.

## Guessing effort with no basis inverts the ranking

Assigning effort by hunch — a sweeping refactor scored effort 2, a config tweak
scored effort 4 — flips the ROI ranking and sends teams at the wrong work first.

**Why:** Effort sits in the denominator, so a wrong effort swings ROI more than any other input.

**Fix:** Anchor effort to a concrete size (files touched, tests needed, review risk) and keep
the 1-5 scale consistent across all findings.

## Letting a costly critical sink below cheap wins

A severity-5 SQL injection with high effort computes a modest ROI and gets buried
under a page of trivial cosmetic fixes.

**Why:** Raw ROI optimizes for cheap value and can rank away an exploitable, business-ending risk.

**Fix:** Apply the security override so every severity-5 security finding jumps to P0 no
matter what its computed ROI is.
