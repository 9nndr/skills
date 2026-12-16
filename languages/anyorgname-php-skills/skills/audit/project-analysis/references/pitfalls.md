---
parent-skill: project-analysis
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/project-analysis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Audit — Project Analysis

## Leaving effort unset or zero in the ROI formula

Omitting `effort` or setting it to 0 breaks `roi_score = (impact * severity *
confidence) / effort` — a division by zero or a wildly inflated rank.

**Why:** A missing denominator silently corrupts the ranking and pushes cheap-looking but expensive fixes to the top.

**Fix:** Always estimate effort on the 1-5 scale (1 = minutes, 5 = a multi-day refactor)
before computing the ROI score.

## Findings asserted without a file location

Writing a finding like "the project has SQL injection" with no `path:line` makes it
unverifiable and it will be ignored or, worse, trusted blindly.

**Why:** Reviewers cannot triage or fix what they cannot locate, and unlocated claims hide false positives.

**Fix:** Attach `evidence: path/to/File.php:42` to every finding; if you cannot cite a
location, downgrade it to a note or drop it.

## Marking every finding critical

Rating all findings high or critical severity flattens the ROI ranking so nothing
stands out and the report loses its prioritising value.

**Why:** If everything is urgent, nothing is; the team cannot tell the genuine emergency from routine cleanup.

**Fix:** Reserve critical for exploitable or data-loss risks, and calibrate severity 1-5
against a shared rubric so the ROI sort stays meaningful.
