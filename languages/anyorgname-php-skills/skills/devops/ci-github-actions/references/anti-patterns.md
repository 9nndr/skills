---
parent-skill: ci-github-actions
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/devops/ci-github-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP CI with GitHub Actions

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Quality gates marked continue-on-error | The pipeline reports success while real failures accumulate, so the gate protects nothing. | Let the analysis and test steps fail the job; fix or explicitly baseline the errors instead of masking them. |
| Referencing actions by a floating branch | An upstream push can change or compromise your pipeline with no commit in your repository, a supply-chain risk. | Pin to a released major tag, or a full commit SHA for security-critical pipelines, and update deliberately. |
| Running composer install with no dependency cache | Every run re-downloads the full dependency tree, wasting minutes and CI budget on unchanged dependencies. | Cache the Composer cache directory keyed on the lockfile hash and install with `--prefer-dist --no-progress`. |
