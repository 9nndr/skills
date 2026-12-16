---
parent-skill: project-analysis
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/project-analysis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Audit — Project Analysis

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Where are you in the audit — no stack profile yet, findings gathered but unmerged,
merged but unranked, or ranked and ready to deliver?

├── findings gathered but overlapping: → merge phase — dedupe findings that describe the same root cause across domains,
merge their evidence, and keep the highest severity so one issue is not counted twice.

├── merged, ready to rank and deliver: → rank-and-deliver phase — delegate ranking to audit/roi-prioritization and formatting
to audit/findings-report, producing the Top 20 by ROI, quick wins, and strategic
backlog as the final findings-ranked deliverable.

├── no stack profile yet: → recon phase — delegate to audit/stack-detection to produce the stack-detected
profile, then scope each domain scan to the frameworks and version it reports.

└── profile ready, no findings yet: → scan phase — sample real files per domain (security, performance, php version,
framework conventions) and emit each issue as a structured, evidence-backed finding.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Security scan | Always run it first — the codebase takes untrusted input (web, API, CLI args) and<br>an exploitable finding outweighs everything else in the ranking. | Never skip it entirely; the only exception is a fully isolated batch tool with no<br>external input, and even then note that you skipped it. |
| 2 | Correctness and version scan | You need to surface version-drift, deprecations, and framework-convention breaks<br>that cause bugs on the target PHP runtime. | The security scan is not done yet; correctness findings should not outrank an<br>unreviewed injection surface. |
| 3 | Performance and maintainability scan | Security and correctness are covered and you want to find hot-path inefficiencies<br>(N+1 queries, missing caches) and maintainability debt. | Higher-priority domains are unfinished; a slow query never outranks an exploit or a<br>data-corruption bug. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A finding was written from a framework assumption (this stack usually has X) without<br>a real file and line behind it. | Grep and open the actual code to confirm or discard it; only keep it with a concrete<br>path:line, otherwise drop it as an unverified hypothesis. | Every retained finding cites a real path:line that a reviewer can open. |
| A security scan and a correctness scan both flag the same line for different reasons,<br>so the same root cause appears as two findings. | Merge them into one finding, union the evidence and tags, keep the highest severity<br>and impact, and record both perspectives in the title. | The merged list has one finding per root cause and no line appears in two separate rows. |
| Domain scans have begun but no stack-detected profile exists, so findings may target<br>the wrong framework or PHP version. | Stop, run audit/stack-detection to produce the profile, then re-scope each scan to<br>the detected frameworks and resolved version. | A stack profile exists and every scan is scoped to the frameworks and version it names. |
| A finding's evidence would paste an API key, password, or customer record from the<br>code into the shared report. | Cite the path:line but redact the value, and raise a separate finding that the secret<br>is committed in the first place. | No report row contains a live credential or PII and a finding flags the committed secret. |
| A broad scan emitted hundreds of low-value findings, drowning the high-ROI ones. | Rank by ROI and deliver the Top 20 plus quick wins and strategic cuts; keep the full<br>list as an appendix rather than dumping it all into the headline report. | The headline shows the ROI-ranked Top 20 and the full list is available but not the lead. |
