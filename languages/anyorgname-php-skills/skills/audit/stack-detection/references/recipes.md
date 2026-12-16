---
parent-skill: stack-detection
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/stack-detection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Audit — Stack Detection

## Recipe: Detect Stack

1. Open composer.json for the declared PHP constraint and requires, then open
composer.lock and record the resolved php version plus every framework package.
   - Verify: You have a resolved PHP version and a list of framework packages with lock line numbers.
2. Read the CI workflow, Dockerfile, and .env to confirm the runtime version and
services, and for Bitrix list bitrix/modules and read version.php for the edition.
   - Verify: The runtime version is reconciled with the lock and any Bitrix modules are listed.
3. Compare the declared constraint, the resolved lock, and the runtime; every mismatch
becomes an audit finding with evidence pointers for each side of the gap.
   - Verify: Each version or framework drift you noticed has a finding with two evidence pointers.

## Recipe: Handoff Profile

1. Collect the resolved php version, frameworks, Bitrix modules, CI matrix, and
services into one structured profile, attaching a `path:line` pointer to each field.
   - Verify: The profile is one structured object where every field carries an evidence pointer.
2. Stamp the profile with a confidence level based on its evidence source (lock is
high, CI is medium, fingerprint is low) and emit it as the stack-detected artifact
the domain scans consume.
   - Verify: The emitted profile states its confidence and is consumed by project-analysis.
