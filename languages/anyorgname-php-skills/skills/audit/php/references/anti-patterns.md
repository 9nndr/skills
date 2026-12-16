---
parent-skill: php
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP Codebase Audit

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Reporting version drift with no call site | An unlocated claim cannot be verified or fixed and is indistinguishable from a guess. | Attach `evidence: path/File.php:line` to every AUD-PHP finding and group repeated<br>hits under one finding with a representative sample of lines. |
| Rewriting code mid-audit | Fixing as you go skews the ROI ranking, leaves the survey incomplete, and mixes untested changes into a review pass. | Record every issue as a finding first, then hand the ranked list to<br>php/migrate-php74-to-php80 for the actual edits. |
| Assuming the PHP version from the framework | Framework support windows are wide, so guessing the PHP version mislabels which APIs are deprecated or removed. | Read `composer.json` `require.php`, the CI matrix, and `php -v`, and record the<br>confirmed target version in the report header. |
