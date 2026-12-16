---
parent-skill: roi-prioritization
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/roi-prioritization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Audit — ROI Prioritization

## Map ROI scores into P0/P1/P2/P3 bands

After ranking, assign bands — P0 for critical, high-ROI findings to fix now, P1 for
high value this cycle, P2 for the backlog, P3 for nice-to-have. Any severity-5
security finding is forced to P0 regardless of its computed ROI.

**Why:** Bands turn a continuous ranking into an actionable plan, and the security override
stops a high-effort critical from being buried by cheap cosmetic wins.

## Show the ROI math beside every ranked finding

Print the four inputs and the computed roi_score next to each finding so a reviewer
can recompute it, for example `(impact 4 * severity 5 * confidence 0.9) / effort 2`.

**Why:** A bare number is not auditable; showing the inputs lets a reviewer challenge a score
instead of trusting it blindly.
