---
parent-skill: findings-report
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/findings-report/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Audit — Findings Report

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Is the finding among the highest ROI, and what is its effort — trivial (<= 2), heavy
(>= 4), or in between?

├── effort <= 2: → Quick wins list — any finding with effort <= 2 goes here, regardless of ROI rank, so
a team can knock out cheap value immediately.

├── effort >= 4: → Strategic backlog — any finding with effort >= 4 goes here so planners can size and
schedule the large, cross-cutting work separately from quick fixes.

└── among the top 20 by ROI: → Top 20 by ROI table — render the finding with its full schema row; it may also
appear in a Quick wins or Strategic cut depending on its effort.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Top 20 by ROI | You need the headline ranking that every reader sees first; it drives the decision<br>about what to fund and fix. | Never omit it — but do not stuff more than 20 rows in; overflow belongs in the full<br>ranked appendix, not the headline. |
| 2 | Quick wins | The reader is an engineer who wants immediately actionable, low-effort fixes to ship<br>this week (effort <= 2). | The audience is planning quarters of work; they need the strategic view instead. |
| 3 | Strategic backlog | The reader is planning larger investments and needs the heavy, cross-cutting work<br>(effort >= 4) sized and grouped separately. | The reader only wants immediate wins; the strategic view will feel like noise to them. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A high-ROI finding also has effort <= 2, so it belongs in both Top 20 and Quick wins. | List it in both sections; the sections are overlapping views of one ranked list, not<br>mutually exclusive buckets, so cross-listing is correct and expected. | The finding appears in each qualifying section with the same id and the same scores. |
| Fewer than 20 findings exist, so a Top 20 table cannot be filled. | Title the section Top findings by ROI and list all of them; do not pad the table with<br>invented or duplicate rows to reach 20. | The headline table lists every real finding and contains no filler rows. |
| Dozens of effort >= 4 findings would make the Strategic section an unreadable wall. | Group the strategic findings by domain, lead each group with its combined ROI, and<br>keep individual rows collapsible so the reader sees themes before detail. | The strategic section is grouped by domain and a reader can scan themes without<br>reading every row. |
| A finding arrives at the report stage without a path:line evidence pointer. | Drop it from the report and log it as unrendered; never emit a finding a reader<br>cannot verify at a specific line. | Every rendered row has a non-empty evidence pointer and dropped findings are logged. |
| A finding is well-evidenced but no concrete fix is known yet. | Render it with an explicit next step (investigate, spike, or reproduce) as the<br>remediation rather than leaving the cell blank, so the reader still has an action. | No rendered finding has an empty remediation cell; unknowns carry a next-step action. |
