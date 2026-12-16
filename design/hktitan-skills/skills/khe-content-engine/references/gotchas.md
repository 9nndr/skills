---
title: gotchas
summary: Lived failures for this skill. Append a one-liner every time the agent gets a detail wrong.
tags: [gotchas, append-only]
---

# Gotchas

This file is **append-only**. Each time the agent (or you) gets a detail wrong in practice, add a one-line gotcha here. Do not edit an entry unless it is outright wrong. Negative examples are the highest-signal content in a skill over time: the instructions should change rarely and this file should grow steadily.

A fault in one owner's drafts belongs in that owner's engine, as a tuned node with a dated line under `## Changes`. This file is for faults in how the skill itself works: a step that misleads, a platform fact that went stale, a gate line that fired wrongly.

## Format

```text
- [YYYY-MM-DD] One-line description of the gotcha. → the fix, and the reference that owns the rule
```

Keep each to one line. Taste calls go in [pov](pov.md), not here.

## Entries

- [2026-11-29] The X repository moved from `660cd74` to `52d4598` with no new entry in its README's Notable Updates, so a reading that checks only the README misses new code: a second scoring mode, split out-of-network factors, a windowed reorder and three promotes-engagement labels, all off by default. → read the difference between the two commits for every file a statement cites, not the README alone; [x-algorithm](x-algorithm.md), S30 to S35
- [2026-11-29] S6 said replies from accounts the viewer does not follow are removed, and the filter it cites has held a switch that lets some through; S20 left out that replies and reposts from followed accounts get the same discount. → a statement that rests on the README is also checked against the code file it names; [x-algorithm](x-algorithm.md), S6 and S31
- [2026-11-29] Ranked by count of outlier posts, One-liner + Text only is first or joint first among the X evidence's patterns in all 14 markets, with an outlier rate under the market's baseline in 13 of them: the count is largest for whatever people post most. → a row leads on its rate against the baseline, never on its count; [x-evidence](x-evidence.md), rule 6
- [2026-11-29] The source's guide lists eight openings and its data holds a ninth, Lead magnet; 7,184 of the 19,070 posts counted carry no opening at all. → a label outside the mapping is left out, and a post with no label is evidence for nothing; [x-evidence](x-evidence.md), From the source's labels to the owner's hook types
- [2026-11-29] A teaching pair was written against an example line on a generated evidence page, the pages were built again, and the line was gone. → a pair or a check that needs a real post takes it from `x-evidence/data/`, which moves only on a refresh; [x-evidence](x-evidence.md), Refreshing
- [2026-11-29] Each market page said it listed the opening and format pairs that clear the bar and showed the five with the most outlier posts: 70 of 153 pairs, and the 83 left out held rows above their baseline that a run then read as the evidence being silent. → a generated page that says every states the count and lists that many, in the order the rule reads them (rate, never count), and the build stops when the two differ; `scripts/x-evidence-build.mjs`, and [x-evidence](x-evidence.md), rule 6
- [2026-11-29] S14 and S15 gave the default weights from `home-mixer/params/param.rs` as the defaults, while `vm-ranker/params.rs` declares the same keys with eight different values and S19, S20, S31 and S32 already took their numbers from that file. → before a default is stated, search the repository for every file that declares its key, and name the file beside the number; [x-algorithm](x-algorithm.md), S36
