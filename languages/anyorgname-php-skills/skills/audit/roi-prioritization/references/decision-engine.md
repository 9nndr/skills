---
parent-skill: roi-prioritization
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/roi-prioritization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Audit — ROI Prioritization

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Is the finding a severity-5 security issue, and if not, how does its computed ROI
score compare to the band thresholds?

├── severity-5 security or highest ROI: → P0 band — fix now. Any severity-5 security finding, plus the highest-ROI findings,
go here regardless of effort.

├── high ROI, not critical: → P1 band — schedule this cycle. High-ROI findings that are not P0 critical belong
here and drive the near-term plan.

└── mid or low ROI: → P2 or P3 band — backlog. Mid-ROI findings land in P2 for the backlog; low-ROI,
cosmetic, or low-confidence findings land in P3 as nice-to-have.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | P0 fix now | The finding is a severity-5 security issue or sits at the very top of the ROI<br>ranking; it blocks the release plan until resolved. | The finding is neither critical nor top-ROI; forcing it into P0 dilutes the band<br>and hides the truly urgent work. |
| 2 | P1 this cycle | The finding has high ROI but is not P0-critical; it is the best value work to<br>schedule for the current cycle. | ROI is only mid-tier or the fix depends on work not yet planned; defer to P2. |
| 3 | P2/P3 backlog | ROI is mid-tier (P2 backlog) or low, cosmetic, or low-confidence (P3 nice-to-have);<br>these are done opportunistically. | The finding is security-critical or clearly high value; demoting it here buries<br>real risk in the backlog. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A severity-5 security finding has high effort, so its raw ROI drops it below cheap<br>cosmetic wins. | Apply the security override — force any severity-5 security finding into P0<br>regardless of its computed ROI, and note the override next to it. | Every severity-5 security finding appears in P0 even when its raw ROI is low. |
| A finding is scored impact 5 without a blast-radius justification, inflating its ROI<br>above better-evidenced findings. | Anchor impact to a concrete blast radius (users affected, data at risk, endpoints<br>touched) and rescore; unjustified 5s drop to a defensible number. | Each impact score cites what makes it that high, and the ranking reflects evidence. |
| A finding would be scored with confidence under 0.5 because the evidence is weak or<br>the pattern may be a false positive. | Either gather more evidence to lift confidence to at least 0.5, or drop the finding;<br>never record a finding you would not stand behind at 0.5. | Every recorded finding has confidence in the 0.5-1.0 band with evidence to match. |
| Two findings compute to the same roi_score, so their relative order is ambiguous. | Apply the tie-break chain — higher severity, then higher impact, then lower effort,<br>then higher confidence, then the finding id as the final deterministic key. | Re-running the ranking produces the identical order every time for the tied findings. |
| A finding is given effort 0, which would make its ROI infinite and swamp the ranking. | Clamp effort to a floor of 1 before dividing, so even a trivial fix has a finite,<br>comparable ROI score. | No finding has effort below 1 and no roi_score is infinite in the ranked output. |
