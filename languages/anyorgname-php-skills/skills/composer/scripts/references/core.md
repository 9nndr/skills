---
parent-skill: scripts
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/composer/scripts/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Composer Scripts

## Document scripts with descriptions

Add a `scripts-descriptions` block so `composer run-script --list` explains what each
script does for new contributors.

**Why:** Discoverability is the point of a shared script; a one-line description turns the
script list into self-service documentation and reduces onboarding questions.

## Use a static-method callable for PHP logic

When a script needs real PHP logic, reference a static method callable
(`"App\\Composer\\Hooks::postInstall"`) instead of packing logic into a shell string.

**Why:** A PHP callable receives a typed `Composer\Script\Event`, is testable, and avoids the
cross-platform shell quoting problems of inline command strings.
