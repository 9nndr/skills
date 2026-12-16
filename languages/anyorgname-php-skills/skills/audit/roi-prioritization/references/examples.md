---
parent-skill: roi-prioritization
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/roi-prioritization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Rank two findings by ROI with the security override

_Two findings compete — a cheap N+1 query and a costly SQL injection. Raw ROI favors
the cheap fix, but the security override must lift the injection to P0. The good path
shows the math and applies the override; the wrong path ranks by ROI blindly._

## GOOD

```text version=8.2
AUD-DB-014  N+1 in report list       impact 4  sev 3  conf 0.9  effort 2
            roi = (4 * 3 * 0.9) / 2 = 5.4   band P1

AUD-SEC-002 SQL injection in search   impact 5  sev 5  conf 0.95 effort 4
            roi = (5 * 5 * 0.95) / 4 = 5.9  band P0 (security override: sev-5)

Ranked:  1) AUD-SEC-002  5.9  P0   2) AUD-DB-014  5.4  P1
# even had the injection's raw ROI been lower, the sev-5 override forces it to P0
```

## Edge Cases

### Exact ROI tie broken by severity

_When: Two findings compute to the same roi_score_

```text version=8.2
AUD-A  impact 4 sev 2 conf 1.0 effort 2  roi = 4.0
AUD-B  impact 4 sev 4 conf 1.0 effort 4  roi = 4.0
# tie -> higher severity wins: AUD-B ranks above AUD-A
```

## BAD

```text version=8.2
# ranked by raw ROI only, no override, no math shown
1) AUD-DB-014  P1   # cheap N+1 wins on ROI
2) AUD-SEC-002 P2   # sev-5 SQL injection buried below a cosmetic fix
```

## WHY

The good path computes ROI transparently, shows every input, and applies the
security override so the severity-5 injection lands in P0 even though a cheaper fix
had comparable ROI. The wrong path ranks by raw ROI alone, hides the math, and
buries an exploitable injection below an N+1 — exactly the failure the override and
the shown-math rule exist to prevent.
