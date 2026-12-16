---
parent-skill: dependency-management
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/composer/dependency-management/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Composer Dependency Management

## Audit dependencies for known vulnerabilities

Run `composer audit` in CI to fail the build when a required package has a known
security advisory, and keep constraints loose enough to absorb patch releases.

**Why:** Locked, un-audited dependencies silently accumulate known CVEs; auditing turns a
supply-chain risk into a visible, blocking signal before deploy.

## Declare platform requirements explicitly

Declare the PHP version and required extensions in `require` (for example
`"php": ">=8.1"` and `"ext-json": "*"`) instead of relying on the developer's
local environment.

**Why:** Explicit platform requirements let Composer reject an incompatible host at install
time rather than failing at runtime, and they document the runtime contract for
every consumer.
