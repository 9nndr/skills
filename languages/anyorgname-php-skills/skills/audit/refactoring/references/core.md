---
parent-skill: refactoring
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/refactoring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Audit — Refactoring Smells

## Cross-link remediation to implementation skills

In each finding's `remediation`, point to the implementation skill that performs the
fix — e.g. reference the no-untested-refactor strategy for hot-path work and value-object
or typed-property skills for extracting collaborators — so the reader knows how to act.

**Why:** The audit's job is to find and prioritise; linking to the how-to skill closes the loop from diagnosis to fix.

## Sample real files before claiming a smell

Open and read the actual files — do not infer smells from names or directory structure.
Confirm class size, call graph, or clone blocks against the real source before writing
the finding.

**Why:** Brownfield code routinely defies naming conventions; unread assumptions produce false positives that waste review time.

## Recommend tests before refactoring hot code

When a finding sits on an untested hot path, the remediation must sequence
characterization tests first and the structural change second — never propose
refactoring critical untested code without a safety net.

**Why:** Refactoring code with no tests silently changes behavior; a characterization suite pins current behavior before any edit.
