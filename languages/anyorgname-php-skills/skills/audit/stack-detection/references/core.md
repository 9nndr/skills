---
parent-skill: stack-detection
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/stack-detection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Audit — Stack Detection

## Emit a structured stack profile as the handoff artifact

Produce a stack-detected profile — php version, frameworks with versions, Bitrix
modules, CI matrix, key services — each field annotated with the evidence path
(`path:line`) it came from, so the domain scans consume facts, not guesses.

**Why:** A structured, evidence-tagged profile is the typed handoff that project-analysis
and the domain scans depend on; free-form prose cannot be composed downstream.

## Never record a stack fact without a path evidence pointer

Every detected fact must cite the file and line it came from (for example
`composer.lock:812`); a claim with no evidence pointer is dropped, not recorded.

**Why:** Evidence pointers let a reviewer confirm each fact and make the resulting findings
auditable rather than assertions to be taken on faith.
