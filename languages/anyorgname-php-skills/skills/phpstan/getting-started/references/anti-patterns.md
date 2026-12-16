---
parent-skill: getting-started
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/getting-started/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHPStan Getting Started

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Adding vendor to the analysed paths | Third-party code produces errors you cannot fix, drowns your own findings, and<br>makes each run far slower for no benefit. | List only your own source directories in `paths`; PHPStan still reads vendor code<br>for type information without analysing it. |
| Silencing errors with a blanket ignore | A blanket ignore or a lowered level hides every future real bug in that scope, not<br>just the one you meant to accept. | Write a specific message regex scoped to a `path`, or adopt a baseline so existing<br>errors are frozen while new code stays fully analysed. |
| Setting level max on day one of a legacy project | A cold max-level run on legacy code surfaces thousands of errors at once, which<br>nobody triages, so the tool gets muted or removed entirely. | Start at level 0, commit a green baseline, and raise the level one step at a time,<br>fixing each step's errors before advancing. |
